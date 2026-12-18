import logging
import time
import warnings
from typing import TYPE_CHECKING, Any, Callable, Dict, Union

if TYPE_CHECKING:
    import httpx

from ...client import errors as client_errors
from ...client.api.compute.archive_sandbox import sync as archive_sandbox
from ...client.api.compute.create_sandbox import sync_detailed as create_sandbox_detailed
from ...client.api.compute.create_sandbox_snapshot import sync as create_sandbox_snapshot
from ...client.api.compute.delete_sandbox import sync as delete_sandbox
from ...client.api.compute.delete_sandbox_snapshot import sync as delete_sandbox_snapshot
from ...client.api.compute.fork_sandbox import sync as fork_sandbox
from ...client.api.compute.get_sandbox import sync as get_sandbox
from ...client.api.compute.list_sandbox_snapshots import sync as list_sandbox_snapshots
from ...client.api.compute.list_sandboxes import sync as list_sandboxes
from ...client.api.compute.restore_sandbox_snapshot import sync as restore_sandbox_snapshot
from ...client.api.compute.unarchive_sandbox import sync as unarchive_sandbox
from ...client.api.compute.update_sandbox import sync as update_sandbox
from ...client.client import Client, client
from ...client.models import (
    Env,
    Metadata,
    Sandbox,
    SandboxForkRequest,
    SandboxForkResponse,
    SandboxInfrastructureError,
    SandboxLifecycle,
    SandboxRestoreResponse,
    SandboxRuntime,
    SandboxRuntimeExtraArgs,
    SandboxSnapshot,
    SandboxSnapshotRequest,
    SandboxSpec,
)
from ...client.models import (
    SandboxNetwork as SandboxNetworkModel,
)
from ...client.models.error import Error
from ...client.models.sandbox_error import SandboxError
from ...client.pagination import PaginatedList, make_paginated_list, normalize_cursor
from ...client.types import UNSET, Unset
from ...common.backoff import ARCHIVE_POLL_MAX_INTERVAL_SECONDS, poll_delay_seconds
from ...common.settings import settings
from ..default.sandbox import (
    ARCHIVE_ENTRY_MAX_WAIT_MS,
    ARCHIVE_ENTRY_STATUS,
    ARCHIVE_MAX_WAIT_MS,
    ARCHIVE_WAIT_POLL_MS,
    ARCHIVING_STATUSES,
    UNARCHIVE_ENTRY_STATUS,
    UNARCHIVING_STATUSES,
    EnvUpdate,
    SandboxAPIError,
    _background_creation_name,
    _create_body,
    _create_deadline,
    _create_error,
    _create_retry_delay,
    _creation_client,
    _creation_poll_delay,
    _CreationWait,
    _explain_create_error,
    _notify_region_unset,
    _raise_if_creation_timeout,
    _request_sent_at,
    _sandbox_name,
    _status_of,
    _unwrap_response,
    _validate_creation_timeout,
    _with_envs,
)
from ..drift import RequestedSandbox, caller_stacklevel, drift_message, requested_from_model
from ..drive_setup import _normalize_mount_drives, _requested_region, _SyncDriveSetup
from ..types import (
    SandboxConfiguration,
    SandboxCreateConfiguration,
    SandboxDriveMountConfiguration,
    SandboxUpdateMetadata,
    SandboxUpdateNetwork,
    SessionWithToken,
)
from .codegen import SyncSandboxCodegen
from .drive import SyncSandboxDrive
from .filesystem import SyncSandboxFileSystem
from .network import SyncSandboxNetwork
from .preview import SyncSandboxPreviews
from .process import SyncSandboxProcess
from .schedule import SyncSandboxSchedules
from .session import SyncSandboxSessions
from .snapshot import SyncSandboxSnapshots
from .system import SyncSandboxSystem

logger = logging.getLogger(__name__)


class _SyncDeleteDescriptor:
    """Descriptor that provides both class-level and instance-level delete functionality."""

    def __init__(self, delete_func: Callable):
        self._delete_func = delete_func

    def __get__(self, instance, owner):
        if instance is None:
            # Called on the class: SyncSandboxInstance.delete("name")
            return self._delete_func
        else:
            # Called on an instance: instance.delete()
            def instance_delete() -> Sandbox:
                """Delete this sandbox; see ``SyncSandboxInstance.delete("name")`` for details."""
                return self._delete_func(instance.metadata.name)

            return instance_delete


def _wait_for_creation(wait: _CreationWait) -> Sandbox:
    """Read a sandbox whose creation goes on in the background until it is DEPLOYED."""
    attempt = 0
    while wait.going():
        attempt += 1
        time.sleep(_creation_poll_delay(attempt))
        try:
            response = get_sandbox(wait.sandbox_name, client=client)
            sandbox = _unwrap_response(response, f"read sandbox {wait.sandbox_name}")
        except Exception as error:
            wait.read_failed(error)
            continue
        if wait.read(sandbox):
            return sandbox
    raise wait.timed_out()


def create_sandbox(
    *,
    client: Client,
    body: Union[Sandbox, Dict[str, Any]],
    create_if_not_exist: bool = False,
) -> Sandbox | SandboxError | None:
    """Send the creation; when it goes on in the background, wait for the sandbox.

    Same as the async ``create_sandbox`` of ``blaxel.core.sandbox.default.sandbox``.
    """
    sent_at = _request_sent_at()
    try:
        response = create_sandbox_detailed(
            client=client, body=body, create_if_not_exist=create_if_not_exist
        )
    except client_errors.UnexpectedStatus as error:
        name = _background_creation_name(error.status_code, error.content, body)
        if name is None:
            raise
        gateway_timeout = error if error.status_code == 504 else None
        wait = _CreationWait(name, gateway_timeout, None if create_if_not_exist else sent_at)
    else:
        name = _background_creation_name(response.status_code, response.content, body)
        if name is None:
            return response.parsed
        wait = _CreationWait(name)
    return _wait_for_creation(wait)


class _SyncSandboxCallDescriptor:
    """Expose an operation as both ``SyncSandboxInstance.op("name")`` and ``instance.op()``.

    Both forms answer a ``SyncSandboxInstance``; the instance form refreshes the
    record it was called on. The archive of a filesystem and its restore run in
    the background, so both forms wait for the sandbox to reach ``target`` unless
    ``wait=False``.
    """

    def __init__(
        self,
        api_call: Callable,
        action: str,
        target: str,
        pending: set[str],
        entry: str,
        doc: str,
    ):
        self._api_call = api_call
        self._action = action
        self._target = target
        self._pending = pending
        self._entry = entry
        self.__doc__ = doc

    def _call(self, sandbox_name: str, wait: bool, max_wait: int, interval: int) -> Sandbox:
        response = self._api_call(sandbox_name)
        sandbox = _unwrap_response(response, f"{self._action} sandbox {sandbox_name}")
        if not wait or _status_of(sandbox) == self._target:
            return sandbox
        return self._wait(sandbox_name, max_wait, interval)

    def _wait(self, sandbox_name: str, max_wait: int, interval: int) -> Sandbox:
        deadline = time.monotonic() + max_wait / 1000
        entry_deadline = time.monotonic() + min(ARCHIVE_ENTRY_MAX_WAIT_MS, max_wait) / 1000
        started = False
        attempt = 0
        while True:
            if started:
                attempt += 1
            remaining = max(deadline - time.monotonic(), 0.0)
            time.sleep(
                min(
                    poll_delay_seconds(attempt, interval / 1000, ARCHIVE_POLL_MAX_INTERVAL_SECONDS),
                    remaining,
                )
            )
            response = get_sandbox(sandbox_name, client=client)
            sandbox = _unwrap_response(response, f"read sandbox {sandbox_name}")
            status = _status_of(sandbox)
            if status == self._target:
                return sandbox
            if status in self._pending:
                started = True
            elif status == self._entry and not started and time.monotonic() < entry_deadline:
                continue
            if status not in self._pending:
                raise SandboxAPIError(
                    f"Sandbox {sandbox_name} is {status} while it should {self._action}"
                )
            if time.monotonic() >= deadline:
                raise SandboxAPIError(
                    f"Sandbox {sandbox_name} is still {status} "
                    f"after waiting {max_wait / 1000:.0f}s for it to {self._action}"
                )

    def __get__(self, instance, owner):
        if instance is None:

            def class_call(
                sandbox_name: str,
                *,
                wait: bool = True,
                max_wait: int = ARCHIVE_MAX_WAIT_MS,
                interval: int = ARCHIVE_WAIT_POLL_MS,
            ) -> "SyncSandboxInstance":
                return SyncSandboxInstance(self._call(sandbox_name, wait, max_wait, interval))

            class_call.__doc__ = self.__doc__
            return class_call

        def instance_call(
            *,
            wait: bool = True,
            max_wait: int = ARCHIVE_MAX_WAIT_MS,
            interval: int = ARCHIVE_WAIT_POLL_MS,
        ) -> "SyncSandboxInstance":
            instance.sandbox = self._call(instance.metadata.name, wait, max_wait, interval)
            instance.config.sandbox = instance.sandbox
            return instance

        instance_call.__doc__ = self.__doc__
        return instance_call


class SyncSandboxInstance:
    """A Blaxel sandbox and the blocking clients that work inside it.

    Get an instance from :meth:`create`, :meth:`create_if_not_exists`,
    :meth:`get`, :meth:`list` or :meth:`from_session` rather than calling the
    constructor. The instance holds the sandbox record as it was when it was
    read; it is not refreshed on its own, so call :meth:`get` again to read the
    current status. For asyncio code, use ``SandboxInstance``, which has the
    same methods as coroutines.

    Attributes:
        sandbox: The ``Sandbox`` record returned by the API.
        config: The record plus the URL and headers used to reach the sandbox.
        process: Runs commands and reads their output (``SyncSandboxProcess``).
        fs: Reads, writes and watches files (``SyncSandboxFileSystem``).
        previews: Exposes sandbox ports on public or private URLs
            (``SyncSandboxPreviews``).
        sessions: Creates short-lived URLs and tokens for clients that must not
            hold an API key (``SyncSandboxSessions``).
        schedules: Manages the sandbox's schedules (``SyncSandboxSchedules``).
        network: Sends HTTP requests to ports inside the sandbox
            (``SyncSandboxNetwork``).
        codegen: Applies code edits and ranks files (``SyncSandboxCodegen``).
        system: Reads health and upgrades the sandbox API (``SyncSandboxSystem``).
        drives: Mounts and unmounts drives (``SyncSandboxDrive``).
        snapshots: Creates and restores snapshots (``SyncSandboxSnapshots``).

    Example:
        ```python
        from blaxel.core import SyncSandboxInstance

        sandbox = SyncSandboxInstance.create_if_not_exists(
            {"name": "my-sandbox", "image": "blaxel/base-image:latest", "region": "us-pdx-1"}
        )
        result = sandbox.process.exec({"command": "echo hello", "wait_for_completion": True})
        print(result.status, result.exit_code, result.stdout)
        ```
    """

    archive: "_SyncSandboxCallDescriptor"
    unarchive: "_SyncSandboxCallDescriptor"

    def __init__(
        self,
        sandbox: Union[Sandbox, SandboxConfiguration],
        force_url: str | None = None,
        headers: Dict[str, str] | None = None,
        params: Dict[str, str] | None = None,
    ):
        if isinstance(sandbox, SandboxConfiguration):
            self.config = sandbox
            self.sandbox = sandbox.sandbox
        else:
            self.sandbox = sandbox
            self.config = SandboxConfiguration(
                sandbox=sandbox,
                force_url=force_url,
                headers=headers,
                params=params,
            )
        self.process = SyncSandboxProcess(self.config)
        self.fs = SyncSandboxFileSystem(self.config, self.process)
        self.previews = SyncSandboxPreviews(self.sandbox)
        self.schedules = SyncSandboxSchedules(self.sandbox)
        self.sessions = SyncSandboxSessions(self.config)
        self.network = SyncSandboxNetwork(self.config)
        self.codegen = SyncSandboxCodegen(self.config)
        self.system = SyncSandboxSystem(self.config)
        self.drives = SyncSandboxDrive(self.config)
        self.snapshots = SyncSandboxSnapshots(self.sandbox, _unwrap_response)

    @property
    def metadata(self):
        """The sandbox metadata: ``name``, ``display_name``, ``labels``, ``url`` and more."""
        return self.sandbox.metadata

    @property
    def status(self):
        """The sandbox status when the record was read, such as ``DEPLOYED`` or ``FAILED``.

        It is not refreshed on its own: call :meth:`get` to read the current status.
        """
        return self.sandbox.status

    @property
    def events(self):
        """The events the platform recorded for this sandbox."""
        return self.sandbox.events

    @property
    def spec(self):
        """The sandbox spec as last read.

        It holds ``runtime`` (image, memory, ports, envs, ttl), ``region``,
        ``lifecycle``, ``network`` and ``volumes``.
        """
        return self.sandbox.spec

    @property
    def errors(self) -> list[SandboxInfrastructureError]:
        """Infrastructure failures the compute plane recorded for this sandbox, oldest first.

        Entries with ``fatal`` set are the ones that moved the sandbox to FAILED; the
        others (e.g. a microVM that exited and restarted) are informational. Only
        returned when a single sandbox is read, never in listings.
        """
        errors = self.sandbox.errors
        return list(errors) if not isinstance(errors, Unset) and errors else []

    @property
    def last_used_at(self):
        """When the sandbox was last used, as reported by the API."""
        return self.sandbox.last_used_at

    @property
    def expires_in(self):
        """Time left before a lifecycle or TTL rule deletes the sandbox, as reported by the API."""
        return self.sandbox.expires_in

    def fetch(self, port: int, path: str = "/", method: str = "GET", **kwargs) -> "httpx.Response":
        """Fetch a resource served on a sandbox port.

        The request goes through the sandbox API (``/port/{port}``) with this
        instance's credentials, so the port does not need a preview. HTTP error
        statuses are returned in the response, not raised.

        Args:
            port: The port number inside the sandbox
            path: Optional path appended after the port (default: "/")
            method: HTTP method (default: "GET")
            **kwargs: Additional arguments forwarded to httpx (e.g. headers, content)

        Returns:
            The ``httpx.Response`` from the service listening on the port.

        Example:
            ```python
            response = sandbox.fetch(3000, "/health")
            print(response.status_code, response.text)
            ```
        """
        return self.network.fetch(port, path, method, **kwargs)

    def snapshot(self, name: str | None = None) -> SandboxSnapshot:
        """Create a point-in-time snapshot of this sandbox.

        Snapshots capture the sandbox state and can be forked into new sandboxes
        or applications.

        Args:
            name: Optional human-readable name for the snapshot.

        .. deprecated:: Use ``sandbox.snapshots.create(name)``.
        """
        body = SandboxSnapshotRequest(name=name) if name is not None else SandboxSnapshotRequest()
        response = create_sandbox_snapshot(
            self.metadata.name,
            client=client,
            body=body,
        )
        return _unwrap_response(response, "create snapshot")

    def list_snapshots(self) -> list[SandboxSnapshot]:
        """List the snapshots of this sandbox.

        .. deprecated:: Use ``sandbox.snapshots.list()``.
        """
        response = list_sandbox_snapshots(
            self.metadata.name,
            client=client,
        )
        return _unwrap_response(response, "list snapshots")

    def delete_snapshot(self, snapshot_id: str) -> None:
        """Delete a snapshot of this sandbox by its ID.

        .. deprecated:: Use ``sandbox.snapshots.delete(name)``.
        """
        response = delete_sandbox_snapshot(
            self.metadata.name,
            snapshot_id,
            client=client,
        )
        _unwrap_response(response, "delete snapshot", allow_none=True)

    def restore(self, snapshot_id: str) -> SandboxRestoreResponse:
        """Restore this sandbox to one of its own snapshots.

        The sandbox keeps its name, its URLs and its previews: the running
        instance is torn down and rebuilt from the snapshot, so everything
        written since the snapshot was taken is lost unless it was snapshotted
        too.

        The restore is asked for without waiting on the instance, the same way a
        fork is: connections to a sandbox still resuming are retried.

        Args:
            snapshot_id: ID of the snapshot to restore this sandbox to.

        .. deprecated:: Use ``sandbox.snapshots.restore(name)``.
        """
        response = restore_sandbox_snapshot(
            self.metadata.name,
            snapshot_id,
            client=client,
        )
        return _unwrap_response(response, "restore snapshot")

    def fork(
        self,
        target_name: str,
        *,
        target_type: str = "sandbox",
        port: int | None = None,
        traffic: int | None = None,
        custom_domain: str | None = None,
        prefix: str | None = None,
        snapshot_id: str | None = None,
        envs: list[Env] | None = None,
        lifecycle: SandboxLifecycle | Dict[str, Any] | None = None,
    ) -> SandboxForkResponse:
        """Fork this sandbox into a new sandbox or application.

        Forking into a sandbox copies this sandbox's live state straight into
        the fork: no snapshot is created, persisted, or listed under this
        sandbox. Pass ``snapshot_id`` to fork from a snapshot taken earlier
        instead. Forking into an application still goes through a snapshot,
        which the application's revision references so that revision can be
        re-activated later.

        Args:
            target_name: Name of the sandbox/application to create.
            target_type: Resource type to fork into ("sandbox" or "application").
            port: Port to expose from the fork.
            traffic: Canary traffic percentage (0-100) for an application fork.
            custom_domain: Custom domain for an application fork.
            prefix: URL prefix for an application fork.
            snapshot_id: Snapshot ID to fork from, instead of this sandbox's
                live state.
            envs: Environment variables the fork runs with, on top of the ones
                the source has: a variable the source already carries takes this
                value in the fork, one it does not is added, and every other
                variable of the source is kept.
            lifecycle: Lifecycle the fork runs with, replacing the source's.
                When omitted, a sandbox fork keeps the source's lifecycle and
                its runtime ttl and expires. Only valid for a sandbox fork.

        Returns:
            The ``SandboxForkResponse`` describing the new resource. Call
            ``SyncSandboxInstance.get(target_name)`` to work with a sandbox fork.

        Raises:
            SandboxAPIError: When the API rejects the fork.
        """
        body = SandboxForkRequest(target_name=target_name, target_type=target_type)
        if port is not None:
            body.port = port
        if traffic is not None:
            body.traffic = traffic
        if custom_domain is not None:
            body.custom_domain = custom_domain
        if prefix is not None:
            body.prefix = prefix
        if snapshot_id is not None:
            body.snapshot_id = snapshot_id
        if envs is not None:
            body.envs = envs
        if lifecycle is not None:
            if isinstance(lifecycle, dict):
                lifecycle = SandboxLifecycle.from_dict(lifecycle) or SandboxLifecycle()
            body.additional_properties["lifecycle"] = lifecycle.to_dict()
        response = fork_sandbox(
            self.metadata.name,
            client=client,
            body=body,
        )
        return _unwrap_response(response, "fork sandbox")

    def wait(self, max_wait: int = 60000, interval: int = 1000) -> "SyncSandboxInstance":
        """Return this instance right away; kept for compatibility.

        A sandbox returned by :meth:`create` is ready to use, so there is
        nothing to wait for. Both arguments are ignored and a deprecation
        warning is logged.

        .. deprecated:: Remove the call.
        """
        logger.warning(
            "⚠️  Warning: sandbox.wait() is deprecated. You don't need to wait for the sandbox to be deployed anymore."
        )
        return self

    @classmethod
    def create(
        cls,
        sandbox: Union[Sandbox, SandboxCreateConfiguration, Dict[str, Any], None] = None,
        safe: bool = False,
        create_if_not_exist: bool = False,
        timeout: int | None = None,
        *,
        mount_drives: "list[SandboxDriveMountConfiguration | dict] | None" = None,
    ) -> "SyncSandboxInstance":
        """Create a sandbox and return it once it is ready to use.

        Missing settings get defaults: image ``blaxel/base-image:latest`` and
        4096 MB of memory. Creating a name that is already taken fails with
        HTTP 409; use :meth:`create_if_not_exists` to reuse the sandbox instead.

        Lifetime: ``ttl`` deletes the sandbox that long after it is created, and
        ``lifecycle`` holds expiration policies of type ``ttl-idle`` (after that
        long without activity), ``ttl-max-age`` (after that long in total) or
        ``date`` (at an ISO 8601 date), each with action ``"delete"``. Durations
        are a number followed by ``s``, ``m``, ``h``, ``d`` or ``w``, such as
        ``"30m"`` or ``"7d"``. ``ttl`` and ``ttl-max-age`` must be at least
        ``5m`` and ``ttl-idle`` at least ``60s``; shorter values get HTTP 400.
        Recipes: https://docs.blaxel.ai/Sandboxes/Lifecycle-recipe

        A creation rejected by a transient authentication failure (403
        ``UNAUTHORIZED`` or 503 ``AUTHENTICATION_UNAVAILABLE``, both answered
        before anything is created) is sent again up to ``CREATE_AUTH_RETRIES``
        times with a short backoff.

        A creation that goes on after the call has answered (HTTP 202 with the
        sandbox still ``DEPLOYING``, or a 504 cut at the edge for a named
        sandbox) is waited for: this reads the sandbox until it is ``DEPLOYED``,
        for up to ``CREATION_WAIT_MAX_SECONDS``. After a 504, a sandbox that
        already held the name before the request is not taken for the new one:
        the 504 is raised.

        Args:
            sandbox: The sandbox to create: a ``SandboxCreateConfiguration``, a
                dict with the same keys (``name``, ``image``, ``memory`` in MB,
                ``ports``, ``envs``, ``volumes``, ``ttl``, ``expires``,
                ``region``, ``lifecycle``, ``network``, ``labels``, ...), or a
                full ``Sandbox`` model. Its name must use lowercase letters,
                digits and single hyphens, at most ``SANDBOX_NAME_MAX_LENGTH``
                (49) characters, like ``my-sandbox-1``. The API rejects any other
                name with a 400, and the SDK never renames it for you: to name a
                sandbox after an external id such as ``sesn_01AbC``, pass the id
                through ``sanitize_sandbox_name`` first (``is_valid_sandbox_name``
                checks a name). Omit the name to let the platform assign one.
                Without a region (here or in ``BL_REGION``) the platform picks
                one and a ``FutureWarning`` is shown once per process.
            safe: When True, make one filesystem call after creation so the
                sandbox API answers before this returns. Errors from that call
                are ignored.
            create_if_not_exist: Prefer :meth:`create_if_not_exists`, which sets
                this flag.
            mount_drives: Drives to mount on the sandbox. Drives are looked up or created
                while the sandbox is being created (a few at a time) and each is mounted
                as soon as the sandbox and that drive are ready. New drives go in the region
                the request sends (or, without one, the region the sandbox gets). On failure
                (cancellation included), unnamed drives this call created and did not mount
                are deleted; named ones are kept (a concurrent call may be using them) and
                listed in the error. If drive setup fails the sandbox is kept and
                SandboxDriveSetupError is raised; if the sandbox cannot be created, its
                error is raised (wrapped in a SandboxDriveSetupError only if a drive
                created for it is left in place).
            timeout: Optional creation deadline in whole seconds (1 to
                ``MAX_CREATION_TIMEOUT_SECONDS``). When the sandbox is not ready
                in time the control plane cancels the creation, releases the
                sandbox and ``SandboxCreationTimeoutError`` is raised. Omitted, the
                platform default deadline applies; an explicit value can only
                shorten it.

        Returns:
            The new ``SyncSandboxInstance``.

        Raises:
            ValueError: When ``timeout`` is out of range, or ``lifecycle`` has an
                unknown policy type or action (checked before any request).
            SandboxCreationTimeoutError: When the sandbox was not ready before
                the deadline.
            SandboxAPIError: When the API rejects the creation, for example
                HTTP 400 for an invalid name or lifecycle value, or HTTP 409 for
                a name already in use. ``status_code`` and ``code`` carry the
                details. Also when a creation waited for ends ``FAILED`` (code
                ``DEPLOYMENT_FAILED``, with the recorded reason) or is still not
                ready after ``CREATION_WAIT_MAX_SECONDS``.
            blaxel.core.client.errors.QuotaExceededError: HTTP 429
                QUOTA_EXCEEDED. Not retryable until usage drops or the quota is
                raised; it is not a RateLimitError.
            blaxel.core.client.errors.RateLimitError: HTTP 429 rate limit
                (WORKSPACE_RATE_LIMIT_EXCEEDED, REGION_RATE_LIMIT_EXCEEDED
                or the older RATE_LIMIT_EXCEEDED). Check ``retryable`` and
                ``retry_after_seconds`` before trying again.
            blaxel.core.client.errors.UnexpectedStatus: For a status the API
                does not document for this call.

        Example:
            ```python
            sandbox = SyncSandboxInstance.create(
                {
                    "name": "my-sandbox",
                    "image": "blaxel/base-image:latest",
                    "memory": 4096,
                    "region": "us-pdx-1",
                    "lifecycle": {
                        "expiration_policies": [
                            {"type": "ttl-idle", "value": "30m", "action": "delete"}
                        ]
                    },
                }
            )
            ```
        """
        mounts = _normalize_mount_drives(mount_drives, create_if_not_exist)
        timeout = _validate_creation_timeout(timeout)
        # No client-side default name: when the caller omits a name we send the
        # creation without metadata.name so the server can assign one and unnamed
        # creations become eligible for warm sandbox pools (ENG-3931).
        default_image = "blaxel/base-image:latest"
        default_memory = 4096
        if (
            sandbox is None
            or isinstance(sandbox, SandboxCreateConfiguration | dict)
            and (
                not isinstance(sandbox, Sandbox)
                and (
                    sandbox is None
                    or "name" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "image" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "memory" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "ports" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "envs" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "volumes" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "ttl" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "expires" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "region" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "lifecycle" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "network" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "snapshot_enabled"
                    in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "labels" in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "termination_grace_period_seconds"
                    in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                    or "standby_grace_period_seconds"
                    in (sandbox if isinstance(sandbox, dict) else sandbox.__dict__)
                )
            )
        ):
            config: SandboxCreateConfiguration
            if sandbox is None:
                config = SandboxCreateConfiguration()
            elif isinstance(sandbox, dict) and not isinstance(sandbox, Sandbox):
                config = SandboxCreateConfiguration.from_dict(sandbox)
            elif isinstance(sandbox, SandboxCreateConfiguration):
                config = sandbox
            else:
                raise ValueError(f"Unexpected sandbox type: {type(sandbox)}")
            name = config.name
            image = config.image or default_image
            memory = config.memory or default_memory
            ports = config._normalize_ports() or UNSET
            envs = config._normalize_envs() or UNSET
            volumes = config._normalize_volumes() or UNSET
            ttl = config.ttl
            expires = config.expires
            region = config.region or settings.region
            # What the caller asked for, read before the defaults above fill the gaps:
            # create_if_not_exists compares only these with the sandbox it gets back.
            requested = RequestedSandbox(
                image=config.image,
                memory=config.memory,
                region=config.region,
                envs=config._normalize_envs(),
            )
            if not region:
                _notify_region_unset("SyncSandboxInstance")
            lifecycle = config.lifecycle
            network = config.network
            snapshot_enabled = config.snapshot_enabled
            extra_args = config.extra_args
            sandbox = Sandbox(
                metadata=Metadata(name=name, labels=config.labels),
                spec=SandboxSpec(
                    runtime=SandboxRuntime(
                        image=image,
                        memory=memory,
                        ports=ports,
                        envs=envs,
                    ),
                    volumes=volumes,
                ),
            )
            if ttl and sandbox.spec.runtime:
                sandbox.spec.runtime.ttl = ttl
            if expires and sandbox.spec.runtime:
                sandbox.spec.runtime.expires = expires.isoformat()
            if config.termination_grace_period_seconds is not None and sandbox.spec.runtime:
                sandbox.spec.runtime.termination_grace_period_seconds = (
                    config.termination_grace_period_seconds
                )
            if config.standby_grace_period_seconds is not None and sandbox.spec.runtime:
                sandbox.spec.runtime.standby_grace_period_seconds = (
                    config.standby_grace_period_seconds
                )
            if region:
                sandbox.spec.region = region
            if lifecycle:
                if type(lifecycle) is dict:
                    lifecycle = SandboxLifecycle.from_dict(lifecycle)
                    assert lifecycle is not None
                    sandbox.spec.lifecycle = lifecycle
                elif type(lifecycle) is SandboxLifecycle:
                    sandbox.spec.lifecycle = lifecycle
                else:
                    raise ValueError(f"Invalid lifecycle type: {type(lifecycle)}")
            if network:
                if isinstance(network, dict):
                    network = SandboxNetworkModel.from_dict(network)
                    assert network is not None
                sandbox.spec.network = network
            if snapshot_enabled is not None and sandbox.spec.runtime:
                sandbox.spec.runtime["snapshotEnabled"] = snapshot_enabled
            if extra_args and sandbox.spec.runtime:
                ea = SandboxRuntimeExtraArgs()
                ea.additional_properties = extra_args
                sandbox.spec.runtime.extra_args = ea
            if config.docker_config and sandbox.spec.runtime:
                # Not in the generated model: sent as an additional property.
                sandbox.spec.runtime["dockerConfig"] = config.docker_config
        else:
            if isinstance(sandbox, dict):
                sandbox = Sandbox.from_dict(sandbox)
            assert isinstance(sandbox, Sandbox)
            requested = requested_from_model(sandbox)

            if not sandbox.metadata:
                sandbox.metadata = Metadata(name=None)
            if not sandbox.spec:
                sandbox.spec = SandboxSpec(
                    runtime=SandboxRuntime(image=default_image, memory=default_memory)
                )
            if not sandbox.spec.runtime:
                sandbox.spec.runtime = SandboxRuntime(image=default_image, memory=default_memory)
            sandbox.spec.runtime.image = sandbox.spec.runtime.image or default_image
            sandbox.spec.runtime.memory = sandbox.spec.runtime.memory or default_memory
        drives = None
        if mounts:
            # Drives are set up alongside the sandbox, in the region this request sends (if it
            # sends none, the control plane picks one and new drives wait for the sandbox).
            drives = _SyncDriveSetup(mounts, _requested_region(sandbox.spec.region))
            drives.start()
        try:
            body = _create_body(sandbox)
            deadline = _create_deadline(timeout)
            attempts = 0
            while True:
                attempts += 1
                try:
                    if timeout is None:
                        response = create_sandbox(
                            client=client, body=body, create_if_not_exist=create_if_not_exist
                        )
                    else:
                        with _creation_client(timeout) as creation_client:
                            response = create_sandbox(
                                client=creation_client,
                                body=body,
                                create_if_not_exist=create_if_not_exist,
                            )
                except client_errors.UnexpectedStatus as e:
                    _raise_if_creation_timeout(e, _sandbox_name(sandbox), timeout)
                    delay = _create_retry_delay(e, attempts, deadline)
                    if delay is None:
                        _explain_create_error(e, _sandbox_name(sandbox), attempts)
                        raise
                else:
                    delay = _create_retry_delay(response, attempts, deadline)
                    if delay is None:
                        break
                logger.debug("Sandbox creation hit a transient authentication failure, retrying")
                time.sleep(delay)

            # Check if response is an error
            if isinstance(response, SandboxError):
                _raise_if_creation_timeout(response, _sandbox_name(sandbox), timeout)
                raise _create_error(response, _sandbox_name(sandbox), attempts)

            if create_if_not_exist:
                # The sandbox already holding the name comes back as is, whatever it was
                # created with. Say so when it is not what was asked for; only a warning.
                drift = drift_message(requested, response)
                if drift:
                    warnings.warn(drift, stacklevel=caller_stacklevel())
            instance = cls(response)
            if safe:
                try:
                    instance.fs.ls("/")
                except Exception:
                    pass
        except BaseException as error:
            if drives is not None:
                left_behind = drives.discard(error)
                # Only when a drive created for the sandbox is left in place.
                if left_behind is not None and isinstance(error, Exception):
                    raise left_behind from error
            raise
        if drives is not None:
            drives.mount(instance)
        return instance

    @classmethod
    def get(cls, sandbox_name: str) -> "SyncSandboxInstance":
        """Read an existing sandbox by name.

        Use it to reconnect to a sandbox created earlier, or to refresh the
        status of an instance you already hold.

        Args:
            sandbox_name: The sandbox name.

        Returns:
            A ``SyncSandboxInstance`` with the current record.

        Raises:
            SandboxAPIError: When the sandbox does not exist (``status_code``
                404) or the API rejects the request. A deleted sandbox is
                still returned, with status ``TERMINATED``, until its
                ``terminated_retention`` (5 minutes by default) has passed.

        Example:
            ```python
            sandbox = SyncSandboxInstance.get("my-sandbox")
            print(sandbox.status)
            ```
        """
        response = get_sandbox(
            sandbox_name,
            client=client,
        )

        # Check if response is an error
        if isinstance(response, Error):
            status_code = response.code if response.code is not UNSET else None
            message = response.message if response.message is not UNSET else response.error
            raise SandboxAPIError(
                message, status_code=status_code, code=response.error, error=response
            )

        if response is None:
            raise SandboxAPIError(f"Sandbox '{sandbox_name}' not found", status_code=404)

        return cls(response)

    @classmethod
    def list(
        cls, limit: int = 50, cursor: str | None = None
    ) -> PaginatedList["SyncSandboxInstance"]:
        """List one page of sandboxes synchronously.

        Args:
            limit: Maximum number of sandboxes to return in this page.
            cursor: Cursor from a previous page. Leave unset for the first page.

        Returns:
            PaginatedList[SyncSandboxInstance]: A list-like page with `.data`, `.meta`,
            `.has_more`, `.next_cursor`, `.next_page()`, and `.auto_paging_iter()`.

        Raises:
            SandboxAPIError: When the API rejects the request.

        Example:
            ```python
            page = SyncSandboxInstance.list(limit=50)

            for sandbox in page.data:
                print(sandbox.metadata.name)

            if page.has_more:
                next_page = page.next_page()

            for sandbox in page.auto_paging_iter():
                print(sandbox.metadata.name)
            ```
        """

        def fetch_page(page_cursor: str | None):
            response = list_sandboxes(
                client=client,
                cursor=normalize_cursor(page_cursor),
                limit=limit,
            )
            if isinstance(response, Error):
                status_code = response.code if response.code is not UNSET else None
                message = response.message if response.message is not UNSET else response.error
                raise SandboxAPIError(
                    message, status_code=status_code, code=response.error, error=response
                )
            return make_paginated_list(response, mapper=cls, fetch_next=fetch_page)

        return fetch_page(cursor)

    @classmethod
    def update_metadata(
        cls, sandbox_name: str, metadata: SandboxUpdateMetadata
    ) -> "SyncSandboxInstance":
        """Update sandbox metadata by merging new metadata with existing metadata.

        The sandbox is read first, then written back with the changes. Given
        labels are added to the existing ones (a label with the same key is
        replaced); no label is removed. The sandbox keeps running.

        Args:
            sandbox_name: The name of the sandbox to update
            metadata: The metadata fields to update (labels and/or display_name)

        Returns:
            A new SyncSandboxInstance with updated metadata

        Raises:
            SandboxAPIError: When the sandbox does not exist or the API rejects
                the update.

        Example:
            ```python
            from blaxel.core.sandbox.types import SandboxUpdateMetadata

            sandbox = SyncSandboxInstance.update_metadata(
                "my-sandbox", SandboxUpdateMetadata(labels={"team": "data"})
            )
            ```
        """
        sandbox_instance = cls.get(sandbox_name)
        sandbox = sandbox_instance.sandbox
        updated_sandbox = Sandbox.from_dict(sandbox.to_dict())
        if updated_sandbox.metadata is None:
            updated_sandbox.metadata = Metadata()
        if metadata.labels is not None:
            if updated_sandbox.metadata.labels is None or updated_sandbox.metadata.labels is UNSET:
                updated_sandbox.metadata.labels = {}
            else:
                # MetadataLabels stores in additional_properties, use to_dict()
                if hasattr(updated_sandbox.metadata.labels, "to_dict"):
                    updated_sandbox.metadata.labels = updated_sandbox.metadata.labels.to_dict()
                else:
                    updated_sandbox.metadata.labels = dict(updated_sandbox.metadata.labels)
            updated_sandbox.metadata.labels.update(metadata.labels)
        if metadata.display_name is not None:
            updated_sandbox.metadata.display_name = metadata.display_name
        response = update_sandbox(
            sandbox_name=sandbox_name,
            client=client,
            body=updated_sandbox,
        )
        return cls(_unwrap_response(response, "update sandbox metadata"))

    @classmethod
    def update_ttl(cls, sandbox_name: str, ttl: str | None) -> "SyncSandboxInstance":
        """Update sandbox TTL without recreating it.

        The TTL counts from the sandbox creation, not from this call: a sandbox
        created two hours ago and given ``"1h"`` is deleted soon after. To
        delete after a period without activity, use :meth:`update_lifecycle`
        with a ``ttl-idle`` policy. Recipes:
        https://docs.blaxel.ai/Sandboxes/Lifecycle-recipe

        Args:
            sandbox_name: The name of the sandbox to update
            ttl: The new TTL value (e.g., "5m", "1h"; minimum 5m), or None/"" to clear.
                Units are ``s``, ``m``, ``h``, ``d`` or ``w``.

        Returns:
            A new SyncSandboxInstance with updated TTL

        Raises:
            SandboxAPIError: When the sandbox does not exist, or with HTTP 400
                when the value is malformed or shorter than 5m.

        Example:
            ```python
            sandbox = SyncSandboxInstance.update_ttl("my-sandbox", "24h")
            ```
        """
        # Get the existing sandbox
        sandbox_instance = cls.get(sandbox_name)
        sandbox = sandbox_instance.sandbox

        # Prepare the updated sandbox object
        updated_sandbox = Sandbox.from_dict(sandbox.to_dict())
        if updated_sandbox.spec is None or updated_sandbox.spec.runtime is None:
            raise ValueError(f"Sandbox {sandbox_name} has invalid spec")

        # Update TTL (None or empty string clears the TTL)
        updated_sandbox.spec.runtime.ttl = None if ttl is None or ttl == "" else ttl

        # Call the update API
        response = update_sandbox(
            sandbox_name=sandbox_name,
            client=client,
            body=updated_sandbox,
        )

        return cls(_unwrap_response(response, "update sandbox TTL"))

    @classmethod
    def update_envs(
        cls, sandbox_name: str, envs: EnvUpdate, *, replace: bool = False
    ) -> "SyncSandboxInstance":
        """Set, change or remove environment variables of a sandbox without recreating it.

        By default the given variables are merged into the current ones: a
        variable with the same name takes the new value, other variables are
        kept. The mapping form changes only the value, so an existing
        variable keeps its ``secret`` flag, and a ``None`` value removes it. With
        ``replace=True``, the given variables replace the whole list.

        The sandbox is redeployed to apply the change: its status goes from
        ``DEPLOYING`` back to ``DEPLOYED`` a few seconds after this call
        returns, and processes started from then on read the new values. Files
        and running processes of the sandbox are not kept across this
        redeploy; keep data you need on a volume. Values are masked (``****``)
        in API responses, including the returned instance; variables you do
        not pass keep their real values.

        Reads the sandbox, then writes it back with the change: two updates of
        the same sandbox at the same time can overwrite each other.

        Args:
            sandbox_name: The name of the sandbox to update
            envs: ``{"NAME": "value"}`` (``None`` removes ``NAME``), or a list of
                ``Env`` / ``{"name", "value", "secret"}`` entries.
            replace: Replace every variable instead of merging into them.

        Returns:
            A new SyncSandboxInstance with the updated variables

        Raises:
            SandboxAPIError: When the sandbox does not exist or the API rejects
                the update.

        Example:
            ```python
            # Set NODE_ENV, change PORT and remove DEBUG; other variables stay.
            SyncSandboxInstance.update_envs(
                "my-sandbox", {"NODE_ENV": "staging", "PORT": "3000", "DEBUG": None}
            )

            # Keep a value secret.
            SyncSandboxInstance.update_envs(
                "my-sandbox", [{"name": "API_KEY", "value": key, "secret": True}]
            )
            ```
        """
        sandbox_instance = cls.get(sandbox_name)
        response = update_sandbox(
            sandbox_name=sandbox_name,
            client=client,
            body=_with_envs(sandbox_instance.sandbox, envs, replace),
        )
        return cls(_unwrap_response(response, "update sandbox envs"))

    @classmethod
    def update_lifecycle(
        cls, sandbox_name: str, lifecycle: SandboxLifecycle | None
    ) -> "SyncSandboxInstance":
        """Update sandbox lifecycle configuration without recreating it.

        The given lifecycle replaces the current one as a whole, so include
        every policy you want to keep. Each expiration policy has a ``type``
        (``ttl-idle``, ``ttl-max-age`` or ``date``), a ``value`` and the action
        ``"delete"``. Durations use ``s``, ``m``, ``h``, ``d`` or ``w``;
        ``ttl-idle`` must be at least ``60s`` and ``ttl-max-age`` at least
        ``5m``. Recipes: https://docs.blaxel.ai/Sandboxes/Lifecycle-recipe

        Args:
            sandbox_name: The name of the sandbox to update
            lifecycle: The new lifecycle configuration, or None to clear

        Returns:
            A new SyncSandboxInstance with updated lifecycle

        Raises:
            SandboxAPIError: When the sandbox does not exist, or with HTTP 400
                when a value is malformed or below its minimum.

        Example:
            ```python
            from blaxel.core.client.models import SandboxLifecycle

            lifecycle = SandboxLifecycle.from_dict(
                {"expiration_policies": [{"type": "ttl-idle", "value": "30m", "action": "delete"}]}
            )
            sandbox = SyncSandboxInstance.update_lifecycle("my-sandbox", lifecycle)
            ```
        """
        # Get the existing sandbox
        sandbox_instance = cls.get(sandbox_name)
        sandbox = sandbox_instance.sandbox

        # Use dict approach to properly serialize null lifecycle
        body = sandbox.to_dict()
        if "spec" not in body:
            raise ValueError(f"Sandbox {sandbox_name} has invalid spec")
        body["spec"]["lifecycle"] = lifecycle.to_dict() if lifecycle is not None else None

        # Call the update API
        response = update_sandbox(
            sandbox_name=sandbox_name,
            client=client,
            body=body,
        )

        return cls(_unwrap_response(response, "update sandbox lifecycle"))

    @classmethod
    def update_network(
        cls, sandbox_name: str, network: SandboxUpdateNetwork
    ) -> "SyncSandboxInstance":
        """Update sandbox network configuration without recreating it.

        The given network configuration replaces the current one. A
        ``SandboxUpdateNetwork`` whose ``network`` is None sends the update
        without a ``network`` field.

        Args:
            sandbox_name: The name of the sandbox to update
            network: The new network configuration

        Returns:
            A new SyncSandboxInstance with updated network configuration

        Raises:
            SandboxAPIError: When the sandbox does not exist or the API rejects
                the configuration.
        """
        sandbox_instance = cls.get(sandbox_name)
        sandbox = sandbox_instance.sandbox

        updated_sandbox = Sandbox.from_dict(sandbox.to_dict())
        if updated_sandbox.spec is None:
            raise ValueError(f"Sandbox {sandbox_name} has invalid spec")

        if network.network is not None:
            if isinstance(network.network, dict):
                updated_sandbox.spec.network = SandboxNetworkModel.from_dict(network.network)
            else:
                updated_sandbox.spec.network = network.network
        else:
            updated_sandbox.spec.network = UNSET

        response = update_sandbox(
            sandbox_name=sandbox_name,
            client=client,
            body=updated_sandbox,
        )

        return cls(_unwrap_response(response, "update sandbox network"))

    @classmethod
    def create_if_not_exists(
        cls,
        sandbox: Union[Sandbox, SandboxCreateConfiguration, Dict[str, Any]],
        timeout: int | None = None,
        *,
        mount_drives: "list[SandboxDriveMountConfiguration | dict] | None" = None,
    ) -> "SyncSandboxInstance":
        """Create the sandbox, or return the one already holding this name.

        ``timeout`` and ``mount_drives`` are forwarded to :meth:`create`.

        The control plane owns the reconciliation: an alive sandbox is returned as
        is, a FAILED/TERMINATED one is replaced, and a deletion or concurrent
        creation still in flight is waited for server-side. A 409 therefore only
        surfaces when the name really cannot be used, and is raised as is.

        A live sandbox is reused as it is, including one in standby: the
        requested image, memory, region, envs and other settings are not
        applied to it. When the image, memory, region or envs you set differ
        from the sandbox returned, a ``UserWarning`` names the differences;
        delete and create again to change them. Without a name in ``sandbox`` this always
        creates a new sandbox. Name rules, defaults and lifetime settings are
        the same as for :meth:`create`; recipes:
        https://docs.blaxel.ai/Sandboxes/Lifecycle-recipe

        Args:
            sandbox: The sandbox to create, in any form :meth:`create` accepts.
                Give it a name so a second call finds the same sandbox.
            timeout: Optional creation deadline in whole seconds, as in
                :meth:`create`.

        Returns:
            The existing or new ``SyncSandboxInstance``.

        Raises:
            ValueError: When ``timeout`` or ``lifecycle`` is invalid.
            SandboxCreationTimeoutError: When a new sandbox was not ready before
                the deadline.
            SandboxAPIError: When the API rejects the request, for example
                HTTP 400 for an invalid name.

        Example:
            ```python
            sandbox = SyncSandboxInstance.create_if_not_exists(
                {"name": "agent-workspace", "region": "us-pdx-1"}
            )
            ```
        """
        create_kwargs: Dict[str, Any] = {} if timeout is None else {"timeout": timeout}
        if mount_drives is not None:
            create_kwargs["mount_drives"] = mount_drives
        return cls.create(sandbox, create_if_not_exist=True, **create_kwargs)

    @classmethod
    def from_session(
        cls, session: Union[SessionWithToken, Dict[str, Any]]
    ) -> "SyncSandboxInstance":
        """Create a sandbox instance from a session with token.

        Use it where the code must not hold a Blaxel API key, such as a browser
        backend or a separate service: create the session with an API key
        elsewhere (``sandbox.sessions.create()``) and pass it here. The
        instance reaches the sandbox through the session URL with the session
        token, so these calls work without an API key until the token
        expires: ``fs.read``, ``fs.write`` (up to 5 MB), ``fs.ls``,
        ``fs.mkdir``, ``fs.rm``, ``process.exec``, ``process.get`` and
        ``process.kill``. Other helpers, such as ``fs.read_binary``,
        ``fs.write_binary``, ``fs.watch`` and log streaming, still read Blaxel
        credentials in this version and raise ``CredentialsError`` without
        them. Its ``metadata.name`` is derived from the session name, not
        read from the API: do not call control-plane methods
        (``previews``, ``sessions``, ``update_*``, ``delete``) on it.

        Args:
            session: A ``SessionWithToken``, or a dict with ``name``, ``url``,
                ``token`` and ``expires_at``.

        Returns:
            A ``SyncSandboxInstance`` bound to the session URL and token. No
            request is made.

        Example:
            ```python
            session = sandbox.sessions.create()
            remote = SyncSandboxInstance.from_session(session)
            remote.fs.write("/tmp/hello.txt", "hi")
            ```
        """
        if isinstance(session, dict):
            session = SessionWithToken.from_dict(session)
        sandbox_name = session.name.split("-")[0] if "-" in session.name else session.name
        sandbox = Sandbox(metadata=Metadata(name=sandbox_name), spec=SandboxSpec())
        # Authenticate with the preview token header only. The bl_preview_token
        # query-param transport exists for browser navigation (which cannot set
        # custom headers); on this programmatic client it would only place the
        # credential in request URLs where it leaks to logs, Referer, and history.
        return cls(
            sandbox=sandbox,
            force_url=session.url,
            headers={"X-Blaxel-Preview-Token": session.token},
        )


def _archive_sandbox_by_name(sandbox_name: str):
    return archive_sandbox(sandbox_name, client=client)


def _unarchive_sandbox_by_name(sandbox_name: str):
    return unarchive_sandbox(sandbox_name, client=client)


def _delete_sandbox_by_name(sandbox_name: str) -> Sandbox:
    """Delete a sandbox by name.

    Exposed as ``SyncSandboxInstance.delete("name")`` and as
    ``sandbox.delete()`` on an instance. The sandbox, its processes and its
    filesystem are removed; persistent volumes and drives attached to it are
    separate resources and are not deleted. The deletion finishes in the
    background, and the name can be reused once it is done. The record stays
    readable for the lifecycle's ``terminated_retention`` (5 minutes by
    default): ``get`` returns it with status ``TERMINATED`` instead of raising
    a 404, and ``list`` no longer includes it. To confirm a deletion, check
    for ``TERMINATED`` or for the name to leave ``list``.

    Args:
        sandbox_name: The sandbox name.

    Returns:
        The ``Sandbox`` record as the API returned it for the deletion.

    Raises:
        SandboxAPIError: When the sandbox does not exist (``status_code`` 404)
            or the API rejects the request.
    """
    response = delete_sandbox(
        sandbox_name,
        client=client,
    )
    return _unwrap_response(response, f"delete sandbox {sandbox_name}")


# Assign the delete descriptor to support both class-level and instance-level calls
SyncSandboxInstance.delete = _SyncDeleteDescriptor(_delete_sandbox_by_name)
SyncSandboxInstance.archive = _SyncSandboxCallDescriptor(
    _archive_sandbox_by_name,
    "archive",
    "ARCHIVED",
    ARCHIVING_STATUSES,
    ARCHIVE_ENTRY_STATUS,
    """Archive a sandbox: keep its filesystem, stop the sandbox.

    The filesystem changes made over the image are exported to the archive store
    and the sandbox is shut down; memory and running processes are lost, and the
    saved processes start again from their configuration when the sandbox is
    unarchived. The export runs in the background: this waits until the sandbox
    is ARCHIVED, pass ``wait=False`` to return as soon as it is launched.

    ``max_wait`` (ms, default 30 minutes) bounds the wait. ``interval`` (ms,
    default 2 seconds) is the delay between status reads until the operation
    starts; later reads back off to at most 10 seconds (or ``interval`` if
    larger) plus a random jitter of up to one ``interval``, never below
    ``interval``.
    """,
)
SyncSandboxInstance.unarchive = _SyncSandboxCallDescriptor(
    _unarchive_sandbox_by_name,
    "unarchive",
    "DEPLOYED",
    UNARCHIVING_STATUSES,
    UNARCHIVE_ENTRY_STATUS,
    """Recreate an archived sandbox from its archive.

    The sandbox is started again from its image, and the archived filesystem is
    written back over it. The sandbox answers, and its terminal is reachable, while the archived
    filesystem is written back over its image. This waits until the restore is
    done and the saved processes are running again; pass ``wait=False`` to return
    while the sandbox is still UNARCHIVING.

    ``max_wait`` (ms, default 30 minutes) bounds the wait. ``interval`` (ms,
    default 2 seconds) is the delay between status reads until the operation
    starts; later reads back off to at most 10 seconds (or ``interval`` if
    larger) plus a random jitter of up to one ``interval``, never below
    ``interval``.
    """,
)
