import contextlib
import io
import json
import logging
import os
import shlex
import socket
import threading
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Union

import httpx

from ...common.settings import settings
from .._copy_no_overwrite import (
    COPY_PATH,
    _copy_body,
    _copy_result,
    _copy_timeout,
    _copy_timeout_error,
)
from ..client.models import Directory, FileRequest, SuccessResponse
from ..output import (
    RangeTrim,
    file_url_path,
    is_directory_listing,
    open_partial_file,
    range_request_header,
)
from ..read_tree import _tree_directory, _tree_request
from ..transient_retry import retry_on_transient_reset
from ..types import (
    CopyResponse,
    SandboxConfiguration,
    SandboxFilesystemFile,
    WatchEvent,
    WatchHandle,
    raise_if_gateway_error,
)
from .action import SyncSandboxAction

logger = logging.getLogger(__name__)

# Multipart upload constants
MULTIPART_THRESHOLD = 5 * 1024 * 1024  # 5MB
CHUNK_SIZE = 5 * 1024 * 1024  # 5MB per part
MAX_PARALLEL_UPLOADS = 3  # Number of parallel part uploads


class SyncSandboxFileSystem(SyncSandboxAction):
    """Read, write and watch files inside a sandbox (synchronous).

    Reach it as ``sandbox.fs``; each call goes to the sandbox API. Absolute
    paths are used as given and relative paths resolve from the sandbox
    working directory. Writes create missing parent directories. An error
    status from the sandbox API raises ``ResponseError``, with the HTTP status
    in ``status``. File search (``find`` and ``grep``) is only on the async
    ``SandboxFileSystem``.

    Example:
        ```python
        sandbox.fs.write("/app/main.py", "print('hi')")
        content = sandbox.fs.read("/app/main.py")
        listing = sandbox.fs.ls("/app")
        print([f.name for f in listing.files])
        ```
    """

    def __init__(self, sandbox_config: SandboxConfiguration, process=None):
        super().__init__(sandbox_config)
        self.process = process

    def mkdir(self, path: str, permissions: str = "0755") -> SuccessResponse:
        """Create a directory and any missing parents.

        Args:
            path: Directory path in the sandbox.
            permissions: Octal permission string for the new directory.

        Returns:
            ``SuccessResponse`` with the created path.

        Raises:
            ResponseError: When the sandbox API rejects the request.
        """
        path = self.format_path(path)
        body = FileRequest(is_directory=True, permissions=permissions)
        with self.get_client() as client_instance:
            response = client_instance.put(f"/filesystem/{path}", json=body.to_dict())
            self.handle_response_error(response)
            return SuccessResponse.from_dict(response.json())

    def write(self, path: str, content: str) -> SuccessResponse:
        """Write a text file, replacing any existing content.

        Missing parent directories are created. Content larger than 5 MB once
        encoded as UTF-8 is uploaded in 5 MB parts, 3 at a time, and the
        upload is aborted if a part fails. Use :meth:`write_binary` for bytes.

        Args:
            path: File path in the sandbox.
            content: Text to write.

        Returns:
            ``SuccessResponse`` with the written path.

        Raises:
            ResponseError: When the sandbox API rejects the request.

        Example:
            ```python
            sandbox.fs.write("/app/config.json", '{"debug": true}')
            ```
        """
        path = self.format_path(path)
        content_size = len(content.encode("utf-8"))
        if content_size > MULTIPART_THRESHOLD:
            content_bytes = content.encode("utf-8")
            return self._upload_with_multipart(path, content_bytes, "0644")
        body = FileRequest(content=content)
        with self.get_client() as client_instance:
            response = client_instance.put(f"/filesystem/{path}", json=body.to_dict())
            self.handle_response_error(response)
            return SuccessResponse.from_dict(response.json())

    def write_binary(self, path: str, content: Union[bytes, bytearray, str]) -> SuccessResponse:
        """Write binary content to a file.

        The file gets permissions ``0644``. Content larger than 5 MB is
        uploaded in 5 MB parts, 3 at a time; smaller content is sent in one
        request.

        Args:
            path: The path in the sandbox to write to.
            content: Binary content as bytes, bytearray, or string path to a
                local file. A ``str`` is always read as a local file path,
                never as text.

        Returns:
            ``SuccessResponse`` with the written path.

        Raises:
            Exception: When the sandbox API rejects a single-request upload.
            ResponseError: When the sandbox API rejects a multipart upload.

        Example:
            ```python
            sandbox.fs.write_binary("/app/logo.png", "./logo.png")
            ```
        """
        path = self.format_path(path)
        if isinstance(content, str):
            local_path = Path(content)
            content = local_path.read_bytes()
        elif isinstance(content, bytearray):
            content = bytes(content)
        if len(content) > MULTIPART_THRESHOLD:
            return self._upload_with_multipart(path, content, "0644")
        url = f"{self.url}/filesystem/{path}"
        headers = {**settings.headers, **self.sandbox_config.headers}

        def put_once() -> SuccessResponse:
            files = {
                "file": (
                    "binary-file.bin",
                    io.BytesIO(content),
                    "application/octet-stream",
                ),
            }
            data = {"permissions": "0644", "path": path}
            with self.get_client() as client_instance:
                response = client_instance.put(url, files=files, data=data, headers=headers)
                if not response.is_success:
                    raise_if_gateway_error(response)
                    raise Exception(
                        f"Failed to write binary: {response.status_code} {response.text}"
                    )
                result = SuccessResponse.from_dict(response.json())
                assert result is not None
                return result

        return retry_on_transient_reset(put_once, retries=settings.fs_part_retries)

    def write_tree(
        self,
        files: List[Union[SandboxFilesystemFile, Dict[str, Any]]],
        destination_path: str | None = None,
    ) -> Directory:
        """Write several text files in one request.

        Each file path is relative to ``destination_path``. Missing
        directories are created and existing files are replaced.

        Args:
            files: ``SandboxFilesystemFile`` objects or dicts with ``path`` and
                ``content``.
            destination_path: Directory that receives the files. Defaults to
                the sandbox working directory.

        Returns:
            The ``Directory`` listing of ``destination_path`` after the write.

        Raises:
            ResponseError: When the sandbox API rejects the request.

        Example:
            ```python
            sandbox.fs.write_tree(
                [
                    {"path": "src/main.py", "content": "print('hi')"},
                    {"path": "README.md", "content": "# App"},
                ],
                "/app",
            )
            ```
        """
        files_dict = {}
        for file in files:
            if isinstance(file, dict):
                file = SandboxFilesystemFile.from_dict(file)
            files_dict[file.path] = file.content
        path = destination_path or ""
        with self.get_client() as client_instance:
            response = client_instance.put(
                f"/filesystem/tree/{path}",
                json={"files": files_dict},
                headers={"Content-Type": "application/json"},
            )
            self.handle_response_error(response)
            return Directory.from_dict(response.json())

    def read(self, path: str) -> str:
        """Read a text file.

        Use :meth:`read_binary` for binary files and :meth:`ls` for
        directories.

        Args:
            path: File path in the sandbox.

        Returns:
            The file content as text.

        Raises:
            ResponseError: When the file does not exist (``status`` 404) or the
                sandbox API rejects the request.
            Exception: When the path is not a regular text file, such as a
                directory.
        """
        path = self.format_path(path)

        def read_once() -> str:
            with self.get_client() as client_instance:
                response = client_instance.get(f"/filesystem/{path}")
                self.handle_response_error(response)
                data = response.json()
                if "content" in data:
                    return data["content"]
                raise Exception("Unsupported file type")

        return retry_on_transient_reset(read_once)

    def read_tree(
        self,
        path: str,
        *,
        patterns: list[str] | None = None,
        exclude_dirs: list[str] | None = None,
        exclude_hidden: bool | None = None,
        max_files: int | None = None,
        max_bytes: int | None = None,
    ) -> Directory:
        """Sync version of ``SandboxFileSystem.read_tree``, with the same parameters and errors."""
        url, params = _tree_request(
            self.format_path(path), patterns, exclude_dirs, exclude_hidden, max_files, max_bytes
        )

        def read_tree_once() -> Directory:
            with self.get_client() as client_instance:
                response = client_instance.get(url, params=params)
                self.handle_response_error(response)
                return _tree_directory(response.json())

        return retry_on_transient_reset(read_tree_once)

    def read_binary(self, path: str) -> bytes:
        """Read binary content from a file.

        Args:
            path: The path in the sandbox to read from.

        Returns:
            The file content as bytes.

        Raises:
            ResponseError: When the file does not exist or the sandbox API
                rejects the request.
        """
        path = self.format_path(path)
        url = f"{self.url}/filesystem/{path}"
        headers = {
            **settings.headers,
            **self.sandbox_config.headers,
            "Accept": "application/octet-stream",
        }

        def read_once() -> bytes:
            with self.get_client() as client_instance:
                response = client_instance.get(url, headers=headers)
                self.handle_response_error(response)
                return response.content

        return retry_on_transient_reset(read_once)

    def read_stream(
        self, path: str, offset: int | None = None, length: int | None = None
    ) -> Iterator[bytes]:
        """Read a file, or a byte range of it, as chunks of bytes.

        The chunks arrive as the sandbox sends them, so the file is never held
        in memory whole. Not retried: a dropped connection raises while
        iterating, and the caller can resume at the offset it reached.

        Args:
            path: The path in the sandbox to read from.
            offset: First byte to read; default 0.
            length: Most bytes to read; default to the end of the file.

        Yields:
            The content, chunk by chunk.

        Raises:
            ResponseError: When the file does not exist, or with status 416
                when ``offset`` is past the end of the file.
            ValueError: For a negative offset or length.
            IsADirectoryError: When ``path`` is a directory.

        Example:
            ```python
            with open("output.jsonl", "wb") as local:
                for chunk in sandbox.fs.read_stream("/app/output.jsonl"):
                    local.write(chunk)
            ```
        """
        range_header = range_request_header(offset, length)
        if length == 0:
            return
        # The client carries the auth headers, and none when the URL is forced.
        url = file_url_path(self.format_path(path))
        headers = {"Accept": "application/octet-stream", **range_header}
        with self.get_client() as client_instance:
            with client_instance.stream("GET", url, headers=headers) as response:
                if not response.is_success:
                    response.read()
                    self.handle_response_error(response)
                if is_directory_listing(response):
                    raise IsADirectoryError(f"Cannot stream {path}: it is a directory, not a file")
                trim = RangeTrim(offset, length, response.status_code)
                for chunk in response.iter_bytes():
                    piece = trim(chunk)
                    if piece:
                        yield piece
                    if trim.done:
                        return

    def download(self, src: str, destination_path: str, mode: int = 0o644) -> None:
        """Download a file from the sandbox to the local filesystem.

        The file is streamed to disk, never held in memory whole, into a
        temporary file next to the destination that replaces any existing
        local file only once the download is complete. A connection reset
        mid-transfer restarts the download, as other reads are retried.
        An existing destination is replaced, not written through: a symlink
        there is replaced by the file, and its directory must be writable.

        Args:
            src: The path in the sandbox to download from.
            destination_path: The local path to save to.
            mode: Local file permissions (default: 0o644).

        Raises:
            ResponseError: When the file cannot be read from the sandbox.
        """
        local_path = Path(destination_path)

        def download_once() -> None:
            partial = local_path.with_name(f"{local_path.name}.{uuid.uuid4().hex}.part")
            try:
                with open_partial_file(partial) as local_file:
                    with contextlib.closing(self.read_stream(src)) as chunks:
                        for chunk in chunks:
                            local_file.write(chunk)
                partial.chmod(mode)
                os.replace(partial, local_path)
            except BaseException:
                partial.unlink(missing_ok=True)
                raise

        retry_on_transient_reset(download_once)

    def rm(self, path: str, recursive: bool = False) -> SuccessResponse:
        """Delete a file or directory.

        Args:
            path: Path in the sandbox.
            recursive: Required to delete a directory that is not empty.

        Returns:
            ``SuccessResponse`` with the deleted path.

        Raises:
            ResponseError: When the path does not exist, a directory is not
                empty and ``recursive`` is False, or the sandbox API rejects
                the request.
        """
        path = self.format_path(path)
        with self.get_client() as client_instance:
            params = {"recursive": "true"} if recursive else {}
            response = client_instance.delete(f"/filesystem/{path}", params=params)
            self.handle_response_error(response)
            return SuccessResponse.from_dict(response.json())

    def ls(self, path: str) -> Directory:
        """List the direct children of a directory.

        Args:
            path: Directory path in the sandbox.

        Returns:
            ``Directory`` with ``files`` and ``subdirectories``.

        Raises:
            ResponseError: When the directory does not exist or the sandbox
                API rejects the request.
            Exception: When the path is a file, not a directory.
        """
        path = self.format_path(path)

        def ls_once() -> Directory:
            with self.get_client() as client_instance:
                response = client_instance.get(f"/filesystem/{path}")
                self.handle_response_error(response)
                data = response.json()
                if not ("files" in data or "subdirectories" in data):
                    raise Exception('{"error": "Directory not found"}')
                result = Directory.from_dict(data)
                assert result is not None
                return result

        return retry_on_transient_reset(ls_once)

    def cp(
        self,
        source: str,
        destination: str,
        max_wait: int = 180000,
        *,
        no_overwrite: bool = False,
    ) -> CopyResponse:
        """Copy files or directories using the cp command.

        Without ``no_overwrite``, runs ``cp -r`` as a sandbox process and waits
        for it to finish.

        Args:
            source: Source path.
            destination: Destination path.
            max_wait: Maximum time to wait for the copy in milliseconds
                (default: 180000).
            no_overwrite: Copy in one sandbox API request that creates every entry
                exclusively; an existing final target raises FileExistsError and is left
                unchanged. Not a transaction: entries created before a failure remain.

        Returns:
            ``CopyResponse`` with the source and destination.

        Raises:
            FileExistsError: With ``no_overwrite``, when the final target exists.
            Exception: When the copy fails, or when this filesystem has no
                process access.
            TimeoutError: When the copy takes longer than ``max_wait``. The
                ``cp`` process is not stopped.
        """
        if no_overwrite:
            body = _copy_body(source, destination)
            timeout = _copy_timeout(max_wait)
            with self.get_client() as client_instance:
                try:
                    response = client_instance.post(COPY_PATH, json=body, timeout=timeout)
                except httpx.TimeoutException as error:
                    raise _copy_timeout_error(source, destination, max_wait) from error
                return _copy_result(response, source, destination, self.handle_response_error)

        if not self.process:
            raise Exception("Process instance not available. Cannot execute cp command.")

        # Quote both paths so the shell treats them as single literal arguments
        # and cannot interpret injected metacharacters.
        command = f"cp -r {shlex.quote(source)} {shlex.quote(destination)}"
        process = self.process.exec({"command": command})
        process = self.process.wait(process.pid, max_wait=max_wait, interval=100)
        if process.status == "failed":
            logs = process.logs if hasattr(process, "logs") else "Unknown error"
            raise Exception(f"Could not copy {source} to {destination} cause: {logs}")
        return CopyResponse(
            message="Files copied",
            source=source,
            destination=destination,
        )

    def watch(
        self,
        path: str,
        callback: Callable[[WatchEvent], None],
        options: Dict[str, Any] | None = None,
    ) -> WatchHandle:
        """Watch for file system changes.

        Only the direct entries of ``path`` are watched. To also watch every
        subdirectory, including ones created later, end the path with ``/**``
        (for example ``"/app/**"``). The watch reports changes made after it
        starts, with no initial snapshot. It runs in a daemon thread that
        calls ``callback``; after ``close()`` the thread exits when the stream
        next sends data.

        Args:
            path: Directory to watch, optionally ending with ``/**``.
            callback: Function called with each ``WatchEvent``, from the watch
                thread. Its ``op`` is ``CREATE``, ``WRITE``, ``REMOVE``,
                ``RENAME`` or ``CHMOD``, ``path`` is the directory holding the
                entry and ``name`` its base name.
            options: Optional dict. ``ignore``: list of substrings; events whose
                path contains one are skipped. ``with_content``: when True,
                read the file and set ``content`` on ``CREATE`` and ``WRITE``
                events. ``on_error``: function called with an exception raised
                while handling an event.

        Returns a WatchHandle that can be used as a context manager:

            with sandbox.fs.watch(path, callback) as handle:
                # do something
            # handle is automatically closed

        Or manually:

            handle = sandbox.fs.watch(path, callback)
            try:
                # do something
            finally:
                handle.close()

        Options: ``with_content``, ``ignore``, ``on_error(exc)``,
        ``on_keepalive()`` (called on each server keepalive, about every 30s, so a
        silent dead stream can be detected) and ``on_close()`` (called when the
        server ends the stream, not when ``close()`` is called).
        """
        path = self.format_path(path)
        closed = threading.Event()
        live: Dict[str, Any] = {}

        def release():
            # The worker may be blocked on an idle socket (the server holds headers
            # until the first event or keepalive). shutdown() wakes that read on
            # every OS; closing the socket from another thread does not.
            stream = live.get("stream")
            if stream is not None:
                try:
                    stream.get_extra_info("socket").shutdown(socket.SHUT_RDWR)
                except Exception:
                    pass

        def trace(event_name: str, info: Dict[str, Any]) -> None:
            if event_name in ("connection.connect_tcp.complete", "connection.start_tls.complete"):
                live["stream"] = info["return_value"]
                if closed.is_set():  # close() ran before the connection existed
                    release()

        if options is None:
            options = {}

        def stream():
            params = {}
            if options.get("ignore"):
                params["ignore"] = ",".join(options["ignore"])
            url = f"{self.url}/watch/filesystem/{path}"
            headers = {**settings.headers, **self.sandbox_config.headers}
            with httpx.Client(timeout=None) as client_instance:
                with client_instance.stream(
                    "GET", url, params=params, headers=headers, extensions={"trace": trace}
                ) as response:
                    if not response.is_success:
                        response.read()
                        raise_if_gateway_error(response)
                        raise Exception(f"Failed to start watching: {response.status_code}")
                    buffer = ""
                    for chunk in response.iter_text():
                        if closed.is_set():
                            break
                        buffer += chunk
                        lines = buffer.split("\n")
                        buffer = lines.pop()  # Keep incomplete line in buffer
                        for line in lines:
                            line = line.strip()
                            if not line:
                                continue
                            if line.startswith("[keepalive]"):
                                if options.get("on_keepalive"):
                                    options["on_keepalive"]()
                                continue
                            try:
                                file_event_data = json.loads(line)
                                file_event = WatchEvent(
                                    op=file_event_data.get("op", ""),
                                    path=file_event_data.get("path", ""),
                                    name=file_event_data.get("name", ""),
                                    content=file_event_data.get("content"),
                                )
                                if options.get("with_content") and file_event.op in [
                                    "CREATE",
                                    "WRITE",
                                ]:
                                    try:
                                        file_path = file_event.path
                                        if file_path.endswith("/"):
                                            file_path = file_path + file_event.name
                                        else:
                                            file_path = file_path + "/" + file_event.name
                                        content = self.read(file_path)
                                        file_event.content = content
                                    except Exception:
                                        file_event.content = None
                                callback(file_event)
                            except json.JSONDecodeError:
                                continue
                            except Exception as e:
                                if options.get("on_error"):
                                    options["on_error"](e)
            # The server ended the stream (e.g. the watched directory was removed).
            if not closed.is_set() and options.get("on_close"):
                closed.set()
                options["on_close"]()

        def run():
            try:
                stream()
            except Exception as e:
                # A failure after close() is our own teardown, not a dead stream.
                if closed.is_set():
                    return
                if options.get("on_error"):
                    options["on_error"](e)
                else:
                    logger.error("fs.watch stream failed for %s: %s", path, e)

        thread = threading.Thread(target=run, daemon=True)
        thread.start()

        def close():
            closed.set()
            release()

        return WatchHandle(close)

    def format_path(self, path: str) -> str:
        """Return ``path`` unchanged; kept for compatibility."""
        return path

    def _initiate_multipart_upload(self, path: str, permissions: str = "0644") -> Dict[str, Any]:
        path = self.format_path(path)
        url = f"{self.url}/filesystem-multipart/initiate/{path}"
        headers = {**settings.headers, **self.sandbox_config.headers}
        body = {"permissions": permissions}
        with self.get_client() as client_instance:
            response = client_instance.post(url, json=body, headers=headers)
            self.handle_response_error(response)
            return response.json()

    def _upload_part(self, upload_id: str, part_number: int, data: bytes) -> Dict[str, Any]:
        url = f"{self.url}/filesystem-multipart/{upload_id}/part"
        headers = {**settings.headers, **self.sandbox_config.headers}
        params = {"partNumber": part_number}

        def put_once() -> Dict[str, Any]:
            files = {"file": ("part", io.BytesIO(data), "application/octet-stream")}
            with self.get_client() as client_instance:
                response = client_instance.put(url, files=files, params=params, headers=headers)
                self.handle_response_error(response)
                return response.json()

        return retry_on_transient_reset(put_once, retries=settings.fs_part_retries)

    def _complete_multipart_upload(
        self, upload_id: str, parts: List[Dict[str, Any]]
    ) -> SuccessResponse:
        url = f"{self.url}/filesystem-multipart/{upload_id}/complete"
        headers = {**settings.headers, **self.sandbox_config.headers}
        body = {"parts": parts}
        with self.get_client() as client_instance:
            response = client_instance.post(url, json=body, headers=headers)
            self.handle_response_error(response)
            return SuccessResponse.from_dict(response.json())

    def _abort_multipart_upload(self, upload_id: str) -> None:
        url = f"{self.url}/filesystem-multipart/{upload_id}/abort"
        headers = {**settings.headers, **self.sandbox_config.headers}
        with self.get_client() as client_instance:
            response = client_instance.delete(url, headers=headers)
            if not response.is_success:
                logger.warning(f"Failed to abort multipart upload: {response.status_code}")

    def _upload_with_multipart(
        self, path: str, data: bytes, permissions: str = "0644"
    ) -> SuccessResponse:
        init_response = self._initiate_multipart_upload(path, permissions)
        upload_id = init_response.get("uploadId")
        if not upload_id:
            raise Exception("Failed to get upload ID from initiate response")
        try:
            size = len(data)
            num_parts = (size + CHUNK_SIZE - 1) // CHUNK_SIZE
            parts: List[Dict[str, Any]] = []
            # Upload parts sequentially but in groups using threads for parallelism
            for i in range(0, num_parts, MAX_PARALLEL_UPLOADS):
                threads = []
                results: Dict[int, Dict[str, Any]] = {}
                exceptions: List[Exception] = []
                results_lock = threading.Lock()

                def make_upload(part_number: int, chunk: bytes):
                    try:
                        result = self._upload_part(upload_id, part_number, chunk)
                    except Exception as error:
                        with results_lock:
                            exceptions.append(error)
                    else:
                        with results_lock:
                            results[part_number] = result

                for j in range(MAX_PARALLEL_UPLOADS):
                    if i + j >= num_parts:
                        break
                    part_number = i + j + 1
                    start = (part_number - 1) * CHUNK_SIZE
                    end = min(start + CHUNK_SIZE, size)
                    chunk = data[start:end]
                    t = threading.Thread(target=make_upload, args=(part_number, chunk))
                    threads.append(t)
                    t.start()
                for t in threads:
                    t.join()
                if exceptions:
                    raise exceptions[0]
                for part_number, r in results.items():
                    parts.append({"partNumber": part_number, "etag": r.get("etag")})
            parts.sort(key=lambda p: p.get("partNumber", 0))
            return self._complete_multipart_upload(upload_id, parts)
        except Exception as error:
            try:
                self._abort_multipart_upload(upload_id)
            except Exception as abort_error:
                logger.warning(f"Failed to abort multipart upload: {abort_error}")
            raise error
