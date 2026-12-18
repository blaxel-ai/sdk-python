import asyncio
import contextlib
import io
import json
import logging
import os
import shlex
import uuid
from pathlib import Path
from typing import Any, AsyncIterator, Callable, Dict, List, Union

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
from ..transient_retry import retry_on_transient_reset_async
from ..types import (
    AsyncWatchHandle,
    CopyResponse,
    SandboxConfiguration,
    SandboxFilesystemFile,
    WatchEvent,
    raise_if_gateway_error,
)
from .action import SandboxAction

# Multipart upload constants
MULTIPART_THRESHOLD = 5 * 1024 * 1024  # 5MB
CHUNK_SIZE = 5 * 1024 * 1024  # 5MB per part
MAX_PARALLEL_UPLOADS = 3  # Number of parallel part uploads

logger = logging.getLogger(__name__)


class SandboxFileSystem(SandboxAction):
    """Read, write, search and watch files inside a sandbox.

    Reach it as ``sandbox.fs``; each call goes to the sandbox API. Absolute
    paths are used as given and relative paths resolve from the sandbox
    working directory. Writes create missing parent directories. An error
    status from the sandbox API raises ``ResponseError``, with the HTTP status
    in ``status``.

    Example:
        ```python
        await sandbox.fs.write("/app/main.py", "print('hi')")
        content = await sandbox.fs.read("/app/main.py")
        listing = await sandbox.fs.ls("/app")
        print([f.name for f in listing.files])
        ```
    """

    def __init__(self, sandbox_config: SandboxConfiguration, process=None):
        super().__init__(sandbox_config)
        self.process = process

    async def mkdir(self, path: str, permissions: str = "0755") -> SuccessResponse:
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

        client = self.get_client()
        response = await client.put(f"/filesystem/{path}", json=body.to_dict())
        try:
            data = json.loads(await response.aread())
            self.handle_response_error(response)
            return SuccessResponse.from_dict(data)
        finally:
            await response.aclose()

    async def write(self, path: str, content: str) -> SuccessResponse:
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
            await sandbox.fs.write("/app/config.json", '{"debug": true}')
            ```
        """
        path = self.format_path(path)

        # Calculate content size in bytes
        content_size = len(content.encode("utf-8"))

        # Use multipart upload for large files
        if content_size > MULTIPART_THRESHOLD:
            content_bytes = content.encode("utf-8")
            return await self._upload_with_multipart(path, content_bytes, "0644")

        # Use regular upload for small files
        body = FileRequest(content=content)

        client = self.get_client()
        response = await client.put(f"/filesystem/{path}", json=body.to_dict())
        try:
            data = json.loads(await response.aread())
            self.handle_response_error(response)
            return SuccessResponse.from_dict(data)
        finally:
            await response.aclose()

    async def write_binary(
        self, path: str, content: Union[bytes, bytearray, str]
    ) -> SuccessResponse:
        """Write binary content to a file.

        The file gets permissions ``0644``. Content larger than 5 MB is
        uploaded in 5 MB parts, 3 at a time; smaller content is sent in one
        request.

        Args:
            path: The path in the sandbox to write to
            content: Binary content as bytes, bytearray, or string path to a local file.
                A ``str`` is always read as a local file path, never as text.

        Returns:
            SuccessResponse indicating success

        Raises:
            Exception: When the sandbox API rejects a single-request upload.
            ResponseError: When the sandbox API rejects a multipart upload.

        Example:
            ```python
            await sandbox.fs.write_binary("/app/logo.png", "./logo.png")
            ```
        """
        path = self.format_path(path)

        # If content is a string, treat it as a file path and read it
        if isinstance(content, str):
            local_path = Path(content)
            content = local_path.read_bytes()
        # Convert bytearray to bytes if necessary
        elif isinstance(content, bytearray):
            content = bytes(content)

        # Use multipart upload for large files
        if len(content) > MULTIPART_THRESHOLD:
            return await self._upload_with_multipart(path, content, "0644")

        url = f"{self.url}/filesystem/{path}"
        headers = {**settings.headers, **self.sandbox_config.headers}

        async def put_once() -> SuccessResponse:
            files = {
                "file": (
                    "binary-file.bin",
                    io.BytesIO(content),
                    "application/octet-stream",
                ),
            }
            data = {"permissions": "0644", "path": path}
            client = self.get_client()
            response = await client.put(url, files=files, data=data, headers=headers)
            try:
                content_bytes = await response.aread()
                if not response.is_success:
                    raise_if_gateway_error(response)
                    error_text = content_bytes.decode("utf-8", errors="ignore")
                    raise Exception(f"Failed to write binary: {response.status_code} {error_text}")
                result = SuccessResponse.from_dict(json.loads(content_bytes))
                assert result is not None
                return result
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(
            put_once,
            retries=settings.fs_part_retries,
        )

    async def write_tree(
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
            await sandbox.fs.write_tree(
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

        client = self.get_client()
        response = await client.put(
            f"/filesystem/tree/{path}",
            json={"files": files_dict},
            headers={"Content-Type": "application/json"},
        )
        try:
            await response.aread()
            self.handle_response_error(response)
            return Directory.from_dict(response.json())
        finally:
            await response.aclose()

    async def read(self, path: str) -> str:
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

        async def read_once() -> str:
            client = self.get_client()
            response = await client.get(f"/filesystem/{path}")
            try:
                data = json.loads(await response.aread())
                self.handle_response_error(response)
                if "content" in data:
                    return data["content"]
                raise Exception("Unsupported file type")
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(read_once)

    async def read_tree(
        self,
        path: str,
        *,
        patterns: list[str] | None = None,
        exclude_dirs: list[str] | None = None,
        exclude_hidden: bool | None = None,
        max_files: int | None = None,
        max_bytes: int | None = None,
    ) -> Directory:
        """Read the whole tree under ``path`` in one request and return the API's ``Directory``.

        ``files`` holds every file below ``path``, with full paths, and each regular
        file (or symlink to one) carries its ``content`` as UTF-8 text.
        ``patterns`` are globs on file names, ``exclude_dirs`` skips directories by
        name and ``exclude_hidden`` skips dot-entries; nothing is excluded by default.
        If more than ``max_files`` (default 10000) files match or they hold more than
        ``max_bytes`` (default 32 MiB), the request fails with a 422 and nothing
        partial is returned. Raises ``RuntimeError`` on an older sandbox API without
        recursive tree reads.
        """
        url, params = _tree_request(
            self.format_path(path), patterns, exclude_dirs, exclude_hidden, max_files, max_bytes
        )

        async def read_tree_once() -> Directory:
            client = self.get_client()
            response = await client.get(url, params=params)
            try:
                await response.aread()
                self.handle_response_error(response)
                return _tree_directory(response.json())
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(read_tree_once)

    async def read_binary(self, path: str) -> bytes:
        """Read binary content from a file.

        Args:
            path: The path in the sandbox to read from

        Returns:
            Binary content as bytes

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

        async def read_once() -> bytes:
            client = self.get_client()
            response = await client.get(url, headers=headers)
            try:
                content = await response.aread()
                self.handle_response_error(response)
                return content
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(read_once)

    async def read_stream(
        self, path: str, offset: int | None = None, length: int | None = None
    ) -> AsyncIterator[bytes]:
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
                async for chunk in sandbox.fs.read_stream("/app/output.jsonl"):
                    local.write(chunk)
            ```
        """
        range_header = range_request_header(offset, length)
        if length == 0:
            return
        # The client carries the auth headers, and none when the URL is forced.
        url = file_url_path(self.format_path(path))
        headers = {"Accept": "application/octet-stream", **range_header}
        async with self.get_client().stream("GET", url, headers=headers) as response:
            if not response.is_success:
                await response.aread()
                self.handle_response_error(response)
            if is_directory_listing(response):
                raise IsADirectoryError(f"Cannot stream {path}: it is a directory, not a file")
            trim = RangeTrim(offset, length, response.status_code)
            async for chunk in response.aiter_bytes():
                piece = trim(chunk)
                if piece:
                    yield piece
                if trim.done:
                    return

    async def download(self, src: str, destination_path: str, mode: int = 0o644) -> None:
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

        async def download_once() -> None:
            partial = local_path.with_name(f"{local_path.name}.{uuid.uuid4().hex}.part")
            try:
                with open_partial_file(partial) as local_file:
                    async with contextlib.aclosing(self.read_stream(src)) as chunks:
                        async for chunk in chunks:
                            local_file.write(chunk)
                partial.chmod(mode)
                os.replace(partial, local_path)
            except BaseException:
                partial.unlink(missing_ok=True)
                raise

        await retry_on_transient_reset_async(download_once)

    async def rm(self, path: str, recursive: bool = False) -> SuccessResponse:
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

        client = self.get_client()
        params = {"recursive": "true"} if recursive else {}
        response = await client.delete(f"/filesystem/{path}", params=params)
        try:
            data = json.loads(await response.aread())
            self.handle_response_error(response)
            return SuccessResponse.from_dict(data)
        finally:
            await response.aclose()

    async def ls(self, path: str) -> Directory:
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

        async def ls_once() -> Directory:
            client = self.get_client()
            response = await client.get(f"/filesystem/{path}")
            try:
                data = json.loads(await response.aread())
                self.handle_response_error(response)
                if not ("files" in data or "subdirectories" in data):
                    raise Exception('{"error": "Directory not found"}')
                result = Directory.from_dict(data)
                assert result is not None
                return result
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(ls_once)

    async def find(
        self,
        path: str,
        type: str | None = None,
        patterns: List[str] | None = None,
        max_results: int | None = None,
        exclude_dirs: List[str] | None = None,
        exclude_hidden: bool | None = None,
    ):
        """Find files and directories.

        Names are matched with glob patterns, not fuzzy matching. By default
        the sandbox returns at most 20 results, skips hidden entries and skips
        common build and dependency directories (``node_modules``, ``.git``,
        ``.venv``, ``dist`` and similar).

        Args:
            path: Path to search in
            type: Type of search ('file' or 'directory')
            patterns: File patterns to include (e.g., ['*.py', '*.json'])
            max_results: Maximum number of results to return (default: 20; 0 returns all)
            exclude_dirs: Directory names to skip. An empty list keeps the default list.
            exclude_hidden: Exclude hidden files and directories (default: True)

        Returns:
            FindResponse with matching files/directories

        Raises:
            ResponseError: When the sandbox API rejects the request.

        Example:
            ```python
            result = await sandbox.fs.find("/app", type="file", patterns=["*.py"])
            for match in result.matches:
                print(match.path)
            ```
        """
        path = self.format_path(path)

        params = {}
        if type is not None:
            params["type"] = type
        if patterns is not None and len(patterns) > 0:
            params["patterns"] = ",".join(patterns)
        if max_results is not None:
            params["maxResults"] = max_results
        if exclude_dirs is not None and len(exclude_dirs) > 0:
            params["excludeDirs"] = ",".join(exclude_dirs)
        if exclude_hidden is not None:
            params["excludeHidden"] = exclude_hidden

        url = f"{self.url}/filesystem-find/{path}"
        headers = {**settings.headers, **self.sandbox_config.headers}

        async def find_once():
            client = self.get_client()
            response = await client.get(url, params=params, headers=headers)
            try:
                data = json.loads(await response.aread())
                self.handle_response_error(response)

                from ..client.models.find_response import FindResponse

                return FindResponse.from_dict(data)
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(find_once)

    async def grep(
        self,
        query: str,
        path: str = "/",
        case_sensitive: bool | None = None,
        context_lines: int | None = None,
        max_results: int | None = None,
        file_pattern: str | None = None,
        exclude_dirs: List[str] | None = None,
    ):
        """Search for text content inside files.

        ``query`` is matched as a plain substring, not a regular expression.
        Common build and dependency directories (``node_modules``, ``.git``,
        ``.venv``, ``dist`` and similar) are skipped by default.

        Args:
            query: Text to search for
            path: Directory path to search in
            case_sensitive: Case sensitive search (default: false)
            context_lines: Number of context lines to include (default: 0, max: 20)
            max_results: Maximum number of results to return (default: 100)
            file_pattern: File pattern to include (e.g., '*.py')
            exclude_dirs: Directory names to skip. An empty list keeps the default list.

        Returns:
            ContentSearchResponse with matching lines

        Raises:
            ResponseError: When the sandbox API rejects the request.

        Example:
            ```python
            result = await sandbox.fs.grep("TODO", "/app", file_pattern="*.py")
            for match in result.matches:
                print(match.path, match.line, match.text)
            ```
        """
        path = self.format_path(path)

        params = {"query": query}
        if case_sensitive is not None:
            params["caseSensitive"] = case_sensitive
        if context_lines is not None:
            params["contextLines"] = context_lines
        if max_results is not None:
            params["maxResults"] = max_results
        if file_pattern is not None:
            params["filePattern"] = file_pattern
        if exclude_dirs is not None and len(exclude_dirs) > 0:
            params["excludeDirs"] = ",".join(exclude_dirs)

        url = f"{self.url}/filesystem-content-search/{path}"
        headers = {**settings.headers, **self.sandbox_config.headers}

        async def grep_once():
            client = self.get_client()
            response = await client.get(url, params=params, headers=headers)
            try:
                data = json.loads(await response.aread())
                self.handle_response_error(response)

                from ..client.models.content_search_response import ContentSearchResponse

                return ContentSearchResponse.from_dict(data)
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(grep_once)

    async def cp(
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
            source: Source path
            destination: Destination path
            max_wait: Maximum time to wait for the copy operation in milliseconds (default: 180000)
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
            client = self.get_client()
            try:
                response = await client.post(COPY_PATH, json=body, timeout=timeout)
            except httpx.TimeoutException as error:
                raise _copy_timeout_error(source, destination, max_wait) from error
            try:
                await response.aread()
                return _copy_result(response, source, destination, self.handle_response_error)
            finally:
                await response.aclose()

        if not self.process:
            raise Exception("Process instance not available. Cannot execute cp command.")

        # Execute cp -r command. Quote both paths so the shell treats them as
        # single literal arguments and cannot interpret injected metacharacters.
        command = f"cp -r {shlex.quote(source)} {shlex.quote(destination)}"
        process = await self.process.exec({"command": command})

        # Wait for process to complete
        process = await self.process.wait(process.pid, max_wait=max_wait, interval=100)

        # Check if process failed
        if process.status == "failed":
            logs = process.logs if hasattr(process, "logs") else "Unknown error"
            raise Exception(f"Could not copy {source} to {destination} cause: {logs}")

        return CopyResponse(message="Files copied", source=source, destination=destination)

    def watch(
        self,
        path: str,
        callback: Callable[[WatchEvent], None],
        options: Dict[str, Any] | None = None,
    ) -> AsyncWatchHandle:
        """Watch for file system changes.

        Only the direct entries of ``path`` are watched. To also watch every
        subdirectory, including ones created later, end the path with ``/**``
        (for example ``"/app/**"``). The watch reports changes made after it
        starts, with no initial snapshot. It runs as a background task, so
        call it from a running event loop.

        Args:
            path: Directory to watch, optionally ending with ``/**``.
            callback: Async function awaited with each ``WatchEvent``. Its
                ``op`` is ``CREATE``, ``WRITE``, ``REMOVE``, ``RENAME`` or
                ``CHMOD``, ``path`` is the directory holding the entry and
                ``name`` its base name.
            options: Optional dict. ``ignore``: list of substrings; events whose
                path contains one are skipped. ``with_content``: when True,
                read the file and set ``content`` on ``CREATE`` and ``WRITE``
                events. ``on_error``: function called with an exception raised
                while handling an event.

        Returns an AsyncWatchHandle that can be used as a context manager:

            async with sandbox.fs.watch(path, callback) as handle:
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
        closed = False

        if options is None:
            options = {}

        async def start_watching():
            nonlocal closed
            params = {}
            if options.get("ignore"):
                params["ignore"] = ",".join(options["ignore"])

            url = f"{self.url}/watch/filesystem/{path}"
            headers = {**settings.headers, **self.sandbox_config.headers}
            async with httpx.AsyncClient(timeout=None) as client_instance:
                async with client_instance.stream(
                    "GET", url, params=params, headers=headers
                ) as response:
                    if not response.is_success:
                        await response.aread()
                        raise_if_gateway_error(response)
                        raise Exception(f"Failed to start watching: {response.status_code}")
                    buffer = ""
                    async for chunk in response.aiter_text():
                        if closed:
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

                                        content = await self.read(file_path)
                                        file_event.content = content
                                    except:
                                        file_event.content = None

                                await callback(file_event)
                            except json.JSONDecodeError:
                                continue
                            except Exception as e:
                                if options.get("on_error"):
                                    options["on_error"](e)

            # The server ended the stream (e.g. the watched directory was removed).
            if not closed and options.get("on_close"):
                closed = True
                options["on_close"]()

        async def watch_and_report():
            try:
                await start_watching()
            except Exception as e:
                # A failure after close() is our own teardown, not a dead stream.
                if closed:
                    return
                if options.get("on_error"):
                    options["on_error"](e)
                else:
                    logger.error("fs.watch stream failed for %s: %s", path, e)

        # Start watching in the background
        task = asyncio.create_task(watch_and_report())

        def close():
            nonlocal closed
            closed = True
            task.cancel()

        return AsyncWatchHandle(close)

    def format_path(self, path: str) -> str:
        """Format path for filesystem operations.

        Simplified to match TypeScript behavior - returns path as-is.
        """
        return path

    # Multipart upload helper methods
    async def _initiate_multipart_upload(
        self, path: str, permissions: str = "0644"
    ) -> Dict[str, Any]:
        """Initiate a multipart upload session."""
        path = self.format_path(path)
        url = f"{self.url}/filesystem-multipart/initiate/{path}"
        headers = {**settings.headers, **self.sandbox_config.headers}
        body = {"permissions": permissions}

        client = self.get_client()
        response = await client.post(url, json=body, headers=headers)
        try:
            self.handle_response_error(response)
            data = json.loads(await response.aread())
            return data
        finally:
            await response.aclose()

    async def _upload_part(self, upload_id: str, part_number: int, data: bytes) -> Dict[str, Any]:
        """Upload a single part of a multipart upload."""
        url = f"{self.url}/filesystem-multipart/{upload_id}/part"
        headers = {**settings.headers, **self.sandbox_config.headers}
        params = {"partNumber": part_number}

        async def put_once() -> Dict[str, Any]:
            files = {"file": ("part", io.BytesIO(data), "application/octet-stream")}
            client = self.get_client()
            response = await client.put(url, files=files, params=params, headers=headers)
            try:
                self.handle_response_error(response)
                result = json.loads(await response.aread())
                return result
            finally:
                await response.aclose()

        return await retry_on_transient_reset_async(
            put_once,
            retries=settings.fs_part_retries,
        )

    async def _complete_multipart_upload(
        self, upload_id: str, parts: List[Dict[str, Any]]
    ) -> SuccessResponse:
        """Complete a multipart upload by assembling all parts."""
        url = f"{self.url}/filesystem-multipart/{upload_id}/complete"
        headers = {**settings.headers, **self.sandbox_config.headers}
        body = {"parts": parts}

        client = self.get_client()
        response = await client.post(url, json=body, headers=headers)
        try:
            self.handle_response_error(response)
            data = json.loads(await response.aread())
            return SuccessResponse.from_dict(data)
        finally:
            await response.aclose()

    async def _abort_multipart_upload(self, upload_id: str) -> None:
        """Abort a multipart upload and clean up all parts."""
        url = f"{self.url}/filesystem-multipart/{upload_id}/abort"
        headers = {**settings.headers, **self.sandbox_config.headers}

        client = self.get_client()
        response = await client.delete(url, headers=headers)
        try:
            # Don't raise error if abort fails - we want to throw the original error
            if not response.is_success:
                logger.warning(f"Failed to abort multipart upload: {response.status_code}")
        finally:
            await response.aclose()

    async def _upload_with_multipart(
        self, path: str, data: bytes, permissions: str = "0644"
    ) -> SuccessResponse:
        """Upload a file using multipart upload for large files."""
        # Initiate multipart upload
        init_response = await self._initiate_multipart_upload(path, permissions)
        upload_id = init_response.get("uploadId")

        if not upload_id:
            raise Exception("Failed to get upload ID from initiate response")

        try:
            size = len(data)
            num_parts = (size + CHUNK_SIZE - 1) // CHUNK_SIZE  # Ceiling division
            parts: List[Dict[str, Any]] = []

            # Upload parts in batches for parallel processing
            for i in range(0, num_parts, MAX_PARALLEL_UPLOADS):
                batch_tasks = []

                for j in range(MAX_PARALLEL_UPLOADS):
                    if i + j >= num_parts:
                        break

                    part_number = i + j + 1
                    start = (part_number - 1) * CHUNK_SIZE
                    end = min(start + CHUNK_SIZE, size)
                    chunk = data[start:end]

                    batch_tasks.append(self._upload_part(upload_id, part_number, chunk))

                # Wait for batch to complete
                batch_results = await asyncio.gather(*batch_tasks)
                parts.extend(
                    [
                        {
                            "partNumber": r.get("partNumber"),
                            "etag": r.get("etag"),
                        }
                        for r in batch_results
                    ]
                )

            # Sort parts by partNumber to ensure correct order
            parts.sort(key=lambda p: p.get("partNumber", 0))

            # Complete the upload
            return await self._complete_multipart_upload(upload_id, parts)
        except Exception as error:
            # Abort the upload on failure
            try:
                await self._abort_multipart_upload(upload_id)
            except Exception as abort_error:
                # Log but don't throw - we want to throw the original error
                logger.warning(f"Failed to abort multipart upload: {abort_error}")
            raise error
