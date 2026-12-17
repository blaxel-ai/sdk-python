import json
import math
from datetime import datetime
from typing import AbstractSet, Any, Awaitable, Callable, Dict, List, NoReturn, TypeVar, Union

import httpx
from attrs import define as _attrs_define

from ..client.models import (
    Env,
    Port,
    PortProtocol,
    Sandbox,
    SandboxLifecycle,
    SandboxNetwork,
    VolumeAttachment,
    VolumeAttachmentType,
)
from ..client.types import UNSET
from ..drive import DriveCreateConfiguration
from ..errors import BlaxelError
from .client import errors as client_errors
from .client.models.error_response import ErrorResponse
from .client.models.process_request import ProcessRequest
from .client.models.process_response import ProcessResponse
from .client.types import Response as ApiResponse


class SandboxPreviewCreateConfiguration:
    """Port shorthand for a preview; existing previews are never reconciled."""

    def __init__(self, port: int, name: str | None = None, public: bool = False):
        self.port = port
        self.name = name
        self.public = public

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SandboxPreviewCreateConfiguration":
        return cls(
            port=data.get("port", 0), name=data.get("name"), public=data.get("public", False)
        )


class SessionCreateOptions:
    def __init__(
        self,
        expires_at: datetime | None = None,
        response_headers: Dict[str, str] | None = None,
        request_headers: Dict[str, str] | None = None,
    ):
        self.expires_at = expires_at
        self.response_headers = response_headers or {}
        self.request_headers = request_headers or {}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionCreateOptions":
        expires_at = None
        if "expires_at" in data and data["expires_at"]:
            if isinstance(data["expires_at"], str):
                expires_at = datetime.fromisoformat(data["expires_at"].replace("Z", "+00:00"))
            elif isinstance(data["expires_at"], datetime):
                expires_at = data["expires_at"]

        return cls(
            expires_at=expires_at,
            response_headers=data.get("response_headers"),
            request_headers=data.get("request_headers"),
        )


class SessionWithToken:
    def __init__(self, name: str, url: str, token: str, expires_at: datetime):
        self.name = name
        self.url = url
        self.token = token
        self.expires_at = expires_at

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionWithToken":
        expires_at = data["expires_at"]
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))

        return cls(
            name=data["name"],
            url=data["url"],
            token=data["token"],
            expires_at=expires_at,
        )


class VolumeBinding:
    """Volume binding configuration for sandbox.

    ``type`` defaults to a persistent volume (an existing volume resource). Set it to
    ``"ephemeral"`` for temporary disk-backed scratch storage created together with the
    sandbox and destroyed when it stops; ephemeral volumes require a positive ``size_mb``.
    """

    def __init__(
        self,
        name: str,
        mount_path: str,
        read_only: bool | None = False,
        type: str | None = None,
        size_mb: int | None = None,
    ):
        self.name = name
        self.mount_path = mount_path
        self.read_only = read_only or False
        self.type = type
        self.size_mb = size_mb

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VolumeBinding":
        # Accept both snake_case and the API/serialized camelCase spellings.
        return cls(
            name=data["name"],
            mount_path=data.get("mount_path", data.get("mountPath")),
            read_only=data.get("read_only", data.get("readOnly", False)),
            type=data.get("type"),
            size_mb=data.get("size_mb", data.get("sizeMb")),
        )


class SandboxDriveMountConfiguration:
    """A drive to mount on the sandbox.

    Give ``drive_name`` for a drive that already exists, or ``create`` (a
    ``DriveCreateConfiguration`` or dict) for a new one. New drives are created in the
    sandbox's region.
    """

    def __init__(
        self,
        mount_path: str,
        drive_name: str | None = None,
        create: DriveCreateConfiguration | dict | None = None,
        drive_path: str = "/",
        read_only: bool = False,
    ):
        self.mount_path = mount_path
        self.drive_name = drive_name
        self.create = create
        self.drive_path = drive_path
        self.read_only = read_only


class SandboxConfiguration:
    def __init__(
        self,
        sandbox: Sandbox,
        force_url: str | None = None,
        headers: Dict[str, str] | None = None,
        params: Dict[str, str] | None = None,
    ):
        self.sandbox = sandbox
        self.force_url = force_url
        self.headers = headers or {}
        self.params = params or {}

    @property
    def metadata(self):
        return self.sandbox.metadata

    @property
    def status(self):
        return self.sandbox.status

    @property
    def spec(self):
        return self.sandbox.spec


class WatchEvent:
    def __init__(self, op: str, path: str, name: str, content: str | None = None):
        self.op = op
        self.path = path
        self.name = name
        self.content = content


class SandboxFilesystemFile:
    def __init__(self, path: str, content: str):
        self.path = path
        self.content = content

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SandboxFilesystemFile":
        return cls(data["path"], data["content"])


class CopyResponse:
    def __init__(self, message: str, source: str, destination: str):
        self.message = message
        self.source = source
        self.destination = destination


class SandboxUpdateMetadata:
    """Configuration for updating sandbox metadata."""

    def __init__(
        self,
        labels: Dict[str, str] | None = None,
        display_name: str | None = None,
    ):
        self.labels = labels
        self.display_name = display_name


class SandboxUpdateNetwork:
    """Configuration for updating sandbox network configuration."""

    def __init__(
        self,
        network: Union[SandboxNetwork, Dict[str, Any]] | None = None,
    ):
        self.network = network


class SandboxCreateConfiguration:
    """Simplified configuration for creating sandboxes with default values.

    Pass it, or a dict with the same keys, to ``SandboxInstance.create``, whose
    docstring lists the fields (``memory`` is in MB) and the name and
    ``lifecycle`` rules.
    """

    def __init__(
        self,
        name: str | None = None,
        image: str | None = None,
        memory: int | None = None,
        ports: Union[List[Port], List[Dict[str, Any]]] | None = None,
        envs: List[Dict[str, str]] | None = None,
        volumes: Union[List[VolumeBinding], List[VolumeAttachment], List[Dict[str, Any]]]
        | None = None,
        ttl: str | None = None,
        expires: datetime | None = None,
        region: str | None = None,
        lifecycle: Union[SandboxLifecycle, Dict[str, Any]] | None = None,
        network: Union[SandboxNetwork, Dict[str, Any]] | None = None,
        snapshot_enabled: bool | None = None,
        labels: Dict[str, str] | None = None,
        extra_args: Dict[str, str] | None = None,
        termination_grace_period_seconds: int | None = None,
        standby_grace_period_seconds: int | None = None,
        docker_config: Union[str, Dict[str, Any]] | None = None,
    ):
        """``docker_config``: registry credentials in Docker config.json format
        (``{"auths": {"ghcr.io": {"auth": "<base64 user:pass>"}}}``) used to pull a
        private registry image. A dict is serialized to JSON."""
        self.name = name
        self.image = image
        self.memory = memory
        self.ports = ports
        self.envs = envs
        self.volumes = volumes
        self.ttl = ttl
        self.expires = expires
        self.region = region
        self.lifecycle = lifecycle
        self.network = network
        self.snapshot_enabled = snapshot_enabled
        self.labels = labels
        self.extra_args = extra_args
        self.termination_grace_period_seconds = termination_grace_period_seconds
        self.standby_grace_period_seconds = standby_grace_period_seconds
        self.docker_config = (
            json.dumps(docker_config) if isinstance(docker_config, dict) else docker_config
        )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SandboxCreateConfiguration":
        expires = data.get("expires")
        if expires and isinstance(expires, str):
            expires = datetime.fromisoformat(expires.replace("Z", "+00:00"))

        lifecycle = data.get("lifecycle")
        if lifecycle and isinstance(lifecycle, dict):
            lifecycle = SandboxLifecycle.from_dict(lifecycle)

        network = data.get("network")
        if network and isinstance(network, dict):
            network = SandboxNetwork.from_dict(network)

        return cls(
            name=data.get("name"),
            image=data.get("image"),
            memory=data.get("memory"),
            ports=data.get("ports"),
            envs=data.get("envs"),
            volumes=data.get("volumes"),
            ttl=data.get("ttl"),
            expires=expires,
            region=data.get("region"),
            lifecycle=lifecycle,
            network=network,
            snapshot_enabled=data.get("snapshot_enabled"),
            labels=data.get("labels"),
            extra_args=data.get("extra_args"),
            termination_grace_period_seconds=data.get("termination_grace_period_seconds"),
            standby_grace_period_seconds=data.get("standby_grace_period_seconds"),
            docker_config=data.get("docker_config"),
        )

    def _normalize_ports(self) -> List[Port] | None:
        """Convert ports to Port objects with default protocol HTTP if not specified."""
        if not self.ports:
            return None

        port_objects = []
        for port in self.ports:
            if isinstance(port, Port):
                # If it's already a Port object, ensure protocol defaults to HTTP
                if port.protocol is UNSET or not port.protocol:
                    port.protocol = PortProtocol.HTTP
                port_objects.append(port)
            elif isinstance(port, dict):
                # Convert dict to Port object with HTTP as default protocol
                port_dict = port.copy()
                if "protocol" not in port_dict or not port_dict["protocol"]:
                    port_dict["protocol"] = "HTTP"
                port_objects.append(Port.from_dict(port_dict))
            else:
                raise ValueError(f"Invalid port type: {type(port)}. Expected Port object or dict.")

        return port_objects

    def _normalize_envs(self) -> List[Env] | None:
        """Convert envs to list of dicts with name and value keys."""
        if not self.envs:
            return None

        env_objects = []
        for env in self.envs:
            if isinstance(env, Env):
                env_objects.append(env)
            elif isinstance(env, dict):
                # Validate that the dict has the required keys
                if "name" not in env or "value" not in env:
                    raise ValueError(
                        f"Environment variable dict must have 'name' and 'value' keys: {env}"
                    )
                env_objects.append(Env(name=env["name"], value=env["value"]))
            else:
                raise ValueError(
                    f"Invalid env type: {type(env)}. Expected dict with 'name' and 'value' keys."
                )

        return env_objects

    def _normalize_volumes(self) -> List[VolumeAttachment] | None:
        """Convert volumes to VolumeAttachment objects.

        A volume with no ``type`` (or ``type="persistent"``) references an existing volume
        resource, exactly as before. A volume with ``type="ephemeral"`` is temporary
        disk-backed scratch storage created together with the sandbox and requires a
        positive ``size_mb``.
        """
        if not self.volumes:
            return None

        volume_objects = []
        for volume in self.volumes:
            if isinstance(volume, VolumeAttachment):
                volume_objects.append(volume)
            elif isinstance(volume, VolumeBinding):
                volume_objects.append(
                    self._build_volume_attachment(
                        name=volume.name,
                        mount_path=volume.mount_path,
                        read_only=volume.read_only,
                        type_=volume.type,
                        size_mb=volume.size_mb,
                    )
                )
            elif isinstance(volume, dict):
                # Accept both snake_case (mount_path) and the API/serialized camelCase
                # (mountPath) spellings, mirroring VolumeAttachment.from_dict, which
                # tolerates both. Users routinely pass the shape produced by to_dict() or
                # the camelCase names used by the API and the other Blaxel SDKs.
                name = volume.get("name")
                mount_path = volume.get("mount_path", volume.get("mountPath"))
                read_only = volume.get("read_only", volume.get("readOnly", False))
                size_mb = volume.get("size_mb", volume.get("sizeMb"))

                # Validate that the dict has the required keys
                if name is None or mount_path is None:
                    raise ValueError(
                        "Volume binding dict must have 'name' and 'mount_path' "
                        f"(or 'mountPath') keys: {volume}"
                    )
                if not isinstance(name, str) or not isinstance(mount_path, str):
                    raise ValueError(
                        f"Volume binding 'name' and 'mount_path' must be strings: {volume}"
                    )

                volume_objects.append(
                    self._build_volume_attachment(
                        name=name,
                        mount_path=mount_path,
                        read_only=read_only,
                        type_=volume.get("type"),
                        size_mb=size_mb,
                    )
                )
            else:
                raise ValueError(
                    f"Invalid volume type: {type(volume)}. Expected VolumeAttachment, VolumeBinding, or dict with 'name' and 'mount_path' keys."
                )

        return volume_objects

    @staticmethod
    def _build_volume_attachment(
        name: str,
        mount_path: str,
        read_only: bool | None,
        type_: str | VolumeAttachmentType | None,
        size_mb: int | None,
    ) -> VolumeAttachment:
        """Build a VolumeAttachment, resolving the optional type and validating ephemeral size."""
        volume_attachment = VolumeAttachment(
            name=name,
            mount_path=mount_path,
            read_only=read_only or False,
        )

        if type_ is not None:
            resolved_type = (
                type_ if isinstance(type_, VolumeAttachmentType) else VolumeAttachmentType(type_)
            )
            volume_attachment.type_ = resolved_type

        if volume_attachment.type_ == VolumeAttachmentType.EPHEMERAL:
            if not isinstance(size_mb, int) or isinstance(size_mb, bool) or size_mb <= 0:
                raise ValueError(
                    f"Ephemeral volume '{name}' must have a positive 'size_mb': {size_mb}"
                )
            volume_attachment.size_mb = size_mb
        elif size_mb is not None:
            volume_attachment.size_mb = size_mb

        return volume_attachment


def raise_error_response(
    error: ErrorResponse, message: str, plain_statuses: AbstractSet[int]
) -> NoReturn:
    """Raise a modeled sandbox API error from a wrapper.

    Statuses in ``plain_statuses`` keep their historical
    ``Exception("<message>: <error>")``. Any other status was undocumented
    before, so the generated client raised its typed error; keep raising that.
    """
    response = error._response
    if response is not None and response.status_code not in plain_statuses:
        raise client_errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    raise Exception(f"{message}: {error.error}")


@_attrs_define
class ProcessRequestWithLog(ProcessRequest):
    on_log: Callable[[str], None] | None = None
    on_stdout: Callable[[str], None] | None = None
    on_stderr: Callable[[str], None] | None = None


class ProcessResponseWithLog:
    """A process response with additional close functionality for stream management."""

    def __init__(self, process_response: ProcessResponse, close_func: Callable[[], None]):
        self._process_response = process_response
        self._close_func = close_func

    def close(self) -> None:
        """Close the log stream without terminating the process."""
        self._close_func()

    def __getattr__(self, name: str) -> Any:
        """Delegate attribute access to the underlying ProcessResponse."""
        return getattr(self._process_response, name)

    def __setattr__(self, name: str, value: Any) -> None:
        """Handle setting attributes, preserving special attributes."""
        if name.startswith("_") or name == "close":
            super().__setattr__(name, value)
        else:
            setattr(self._process_response, name, value)


class ResponseError(BlaxelError):
    # Unlike the base, this legacy exception always has an HTTP response.
    response: httpx.Response

    def __init__(self, response: httpx.Response):
        data_error = {}
        data = None
        body = ""
        if response.content:
            try:
                data = response.json()
                # Keep the legacy data object and its mutation semantics.
                # Only the new body field gets a copy without status/statusText.
                body = dict(data) if isinstance(data, dict) else data
                data_error = data
            except Exception:
                data = response.text
                body = data
                data_error["response"] = data
        if response.status_code:
            data_error["status"] = response.status_code
        if response.reason_phrase:
            data_error["statusText"] = response.reason_phrase

        # This response was already retained on main; add metadata directly
        # rather than create a snapshot for the existing legacy field.
        super().__init__(
            str(data_error), status=response.status_code, body=body, headers=response.headers
        )
        self.response = response  # pyright: ignore[reportIncompatibleVariableOverride]
        self.data = data
        self.error = None

    @classmethod
    def from_api_response(cls, response: ApiResponse[Any]) -> "ResponseError":
        """Wrap a generated-client ``Response`` so every sandbox call raises one error type.

        A response the gateway answered itself becomes a ``GatewayError``.
        """
        return response_error(
            httpx.Response(
                int(response.status_code),
                content=response.content,
                headers=dict(response.headers),
            )
        )


# Gateway codes the SDK knows can clear on their own. Any other code, including
# ones newer than this SDK (such as WORKLOAD_DELETED), is never retryable.
_TRANSIENT_GATEWAY_CODES = frozenset(
    {
        "WORKLOAD_UNAVAILABLE",
        "WORKLOAD_UNREACHABLE",
        "ROUTING_UNAVAILABLE",
        "UPSTREAM_CONNECT_FAILED",
        "UPSTREAM_CONNECT_TIMEOUT",
        "UPSTREAM_ERROR",
        "UPSTREAM_TIMEOUT",
        "GATEWAY_INTERNAL_ERROR",
    }
)


class GatewayError(ResponseError):
    """The Blaxel gateway answered for the sandbox: the request did not reach it, or it is gone.

    The gateway marks these answers with ``X-Blaxel-Source: platform``. ``code``
    is the gateway's error code (for example ``WORKLOAD_UNAVAILABLE`` while the
    sandbox is not running, or ``WORKLOAD_DELETED`` once it was deleted and
    must be recreated), and ``str(error)`` starts with it::

        WORKLOAD_UNAVAILABLE (404): Resource sandbox/my-sandbox is currently not available

    ``status``, ``dispatch_state`` (``not_dispatched`` or ``dispatched_unknown``),
    ``safe_to_retry_request`` and ``action`` come from the gateway's error body.
    ``retryable`` is True only for a code this SDK knows to be temporary that
    the gateway did not mark as final, so an unknown code is never retried.
    A subclass of ``ResponseError``: ``except ResponseError`` still catches it.
    """

    def __init__(self, response: httpx.Response):
        super().__init__(response)
        code = self.code if isinstance(self.code, str) and self.code else None
        if code is None:
            code = response.headers.get("x-blaxel-error-code") or None
        self.code = code
        if self.dispatch_state is None:
            self.dispatch_state = response.headers.get("x-blaxel-dispatch-state") or None
        self.retryable = code in _TRANSIENT_GATEWAY_CODES and self.retryable is not False
        reason = self._gateway_message() or response.reason_phrase or "gateway error"
        self.message = reason
        self.args = (f"{code or 'GATEWAY_ERROR'} ({response.status_code}): {reason}",)

    def _gateway_message(self) -> str | None:
        error = self.body.get("error") if isinstance(self.body, dict) else None
        message = error.get("message") if isinstance(error, dict) else None
        return " ".join(message.split()) if isinstance(message, str) and message else None

    def __str__(self) -> str:
        return str(self.args[0])


def is_gateway_response(response: httpx.Response) -> bool:
    """True when the Blaxel gateway answered itself instead of forwarding to the sandbox."""
    return (
        not response.is_success
        and response.headers.get("x-blaxel-source", "").strip().lower() == "platform"
    )


def response_error(response: httpx.Response) -> ResponseError:
    """The error to raise for a failed sandbox response: ``GatewayError`` when the gateway answered."""
    return GatewayError(response) if is_gateway_response(response) else ResponseError(response)


def raise_if_gateway_error(response: httpx.Response) -> None:
    """Raise ``GatewayError`` for a gateway answer; the response body must already be read."""
    if is_gateway_response(response):
        raise GatewayError(response)


ParsedT = TypeVar("ParsedT")


def api_result(response: ApiResponse[Any], model: type[ParsedT]) -> ParsedT:
    """Return the parsed body of a generated-client ``Response`` when it is a ``model``.

    Anything else (an error status, an ``ErrorResponse`` body, an undocumented
    status the client did not parse) raises ``ResponseError``.
    """
    if response.status_code < 300 and isinstance(response.parsed, model):
        return response.parsed
    raise ResponseError.from_api_response(response)


# GET /process/{identifier}/wait holds at most this long: just under the gateway's 120s cut.
PROCESS_WAIT_MAX_SECONDS = 119


def wait_seconds(remaining: float) -> int:
    """Server-side hold for one long-poll, given the seconds left on the caller's deadline."""
    return max(1, math.ceil(min(PROCESS_WAIT_MAX_SECONDS, remaining)))


def wait_request_timeout(seconds: int, remaining: float) -> httpx.Timeout:
    """Client timeout for a long-poll: outlast the server hold, but end near the caller's deadline.

    A held request cannot be interrupted, so the remaining time also caps it.
    """
    total = min(seconds + 10.0, remaining + 1.0)
    return httpx.Timeout(total, connect=min(10.0, total))


def is_missing_route(response: httpx.Response) -> bool:
    """True for gin's plain-text 404 on an unknown route (sandbox older than the endpoint).

    A JSON 404 is the endpoint saying the process does not exist.
    """
    if response.status_code != 404:
        return False
    try:
        response.json()
    except ValueError:
        return True
    return False


# -----------------------------
# Code Interpreter shared types
# -----------------------------

T = TypeVar("T")

# Generic output handler type
OutputHandler = Callable[[T], Any]


class OutputMessage:
    def __init__(self, text: str, timestamp: float | None, is_stderr: bool):
        self.text = text
        self.timestamp = timestamp
        self.is_stderr = is_stderr


class Result:
    def __init__(self, **kwargs: Any):
        for key, value in kwargs.items():
            setattr(self, key, value)


class ExecutionError:
    def __init__(self, name: str, value: Any, traceback: Any):
        self.name = name
        self.value = value
        self.traceback = traceback


class Logs:
    def __init__(self):
        self.stdout: List[str] = []
        self.stderr: List[str] = []


class Execution:
    def __init__(self):
        self.results: List[Result] = []
        self.logs: Logs = Logs()
        self.error: ExecutionError | None = None
        self.execution_count: int | None = None


class Context:
    def __init__(self, id: str):
        self.id = id

    @classmethod
    def from_json(cls, data: Dict[str, Any]) -> "Context":
        return cls(id=str(data.get("id") or data.get("context_id") or ""))


class StreamHandle:
    """Handle for managing a streaming operation (sync version).

    Can be used as a context manager for automatic cleanup:

        with sandbox.process.stream_logs(name, options) as handle:
            # do something
        # handle is automatically closed

    Or used manually:

        handle = sandbox.process.stream_logs(name, options)
        try:
            # do something
        finally:
            handle.close()
    """

    def __init__(
        self,
        close_func: Callable[[], None],
        wait_func: Callable[[float | None], None] | None = None,
    ):
        self._close_func = close_func
        self._wait_func = wait_func
        self._closed = False

    def close(self) -> None:
        """Close the stream and stop receiving data."""
        if not self._closed:
            self._close_func()
            self._closed = True

    def wait(self, timeout: float | None = None) -> None:
        """Wait for the stream to complete.

        Args:
            timeout: Maximum time to wait in seconds. None means wait indefinitely.
        """
        if self._wait_func:
            self._wait_func(timeout)

    @property
    def closed(self) -> bool:
        """Returns True if the stream handle has been closed."""
        return self._closed

    def __enter__(self) -> "StreamHandle":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    # Backward compatibility: support dict-like access
    def __getitem__(self, key: str) -> Callable[[], None]:
        if key == "close":
            return self.close
        if key == "wait":
            return self.wait  # type: ignore[return-value]
        raise KeyError(key)


class AsyncStreamHandle:
    """Handle for managing a streaming operation (async version).

    Can be used as an async context manager for automatic cleanup:

        async with sandbox.process.stream_logs(name, options) as handle:
            # do something
        # handle is automatically closed

    Or used manually:

        handle = sandbox.process.stream_logs(name, options)
        try:
            # do something
        finally:
            handle.close()
    """

    def __init__(
        self,
        close_func: Callable[[], None],
        wait_func: Callable[[], Awaitable[None]] | None = None,
    ):
        self._close_func = close_func
        self._wait_func = wait_func
        self._closed = False

    def close(self) -> None:
        """Close the stream and stop receiving data."""
        if not self._closed:
            self._close_func()
            self._closed = True

    async def wait(self, timeout: float | None = None) -> None:
        """Wait for the stream to complete.

        Args:
            timeout: Maximum time to wait in seconds. None means wait indefinitely.
        """
        if self._wait_func:
            if timeout is not None:
                import asyncio

                await asyncio.wait_for(self._wait_func(), timeout=timeout)
            else:
                await self._wait_func()

    @property
    def closed(self) -> bool:
        """Returns True if the stream handle has been closed."""
        return self._closed

    async def __aenter__(self) -> "AsyncStreamHandle":
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    # Also support sync context manager for convenience
    def __enter__(self) -> "AsyncStreamHandle":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    # Backward compatibility: support dict-like access
    def __getitem__(self, key: str) -> Callable[[], None]:
        if key == "close":
            return self.close
        if key == "wait":
            return self.wait  # type: ignore[return-value]
        raise KeyError(key)


class WatchHandle:
    """Handle for managing a file system watch operation (sync version).

    Can be used as a context manager for automatic cleanup:

        with sandbox.fs.watch(path, callback) as handle:
            # do something
        # handle is automatically closed

    Or used manually:

        handle = sandbox.fs.watch(path, callback)
        try:
            # do something
        finally:
            handle.close()
    """

    def __init__(self, close_func: Callable[[], None]):
        self._close_func = close_func
        self._closed = False

    def close(self) -> None:
        """Close the watch and stop receiving events."""
        if not self._closed:
            self._close_func()
            self._closed = True

    @property
    def closed(self) -> bool:
        """Returns True if the watch handle has been closed."""
        return self._closed

    def __enter__(self) -> "WatchHandle":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    # Backward compatibility: support dict-like access
    def __getitem__(self, key: str) -> Callable[[], None]:
        if key == "close":
            return self.close
        raise KeyError(key)


class AsyncWatchHandle:
    """Handle for managing a file system watch operation (async version).

    Can be used as an async context manager for automatic cleanup:

        async with sandbox.fs.watch(path, callback) as handle:
            # do something
        # handle is automatically closed

    Or used manually:

        handle = sandbox.fs.watch(path, callback)
        try:
            # do something
        finally:
            handle.close()
    """

    def __init__(self, close_func: Callable[[], None]):
        self._close_func = close_func
        self._closed = False

    def close(self) -> None:
        """Close the watch and stop receiving events."""
        if not self._closed:
            self._close_func()
            self._closed = True

    @property
    def closed(self) -> bool:
        """Returns True if the watch handle has been closed."""
        return self._closed

    async def __aenter__(self) -> "AsyncWatchHandle":
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    # Also support sync context manager for convenience
    def __enter__(self) -> "AsyncWatchHandle":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    # Backward compatibility: support dict-like access
    def __getitem__(self, key: str) -> Callable[[], None]:
        if key == "close":
            return self.close
        raise KeyError(key)
