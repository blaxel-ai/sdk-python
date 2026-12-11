"""
This module provides classes for handling device-based authentication,
including device login processes and bearer token management. It facilitates token refreshing
and authentication flows using device codes and bearer tokens.
"""

import base64
import json
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta
from logging import getLogger
from pathlib import Path
from typing import AsyncGenerator, Dict, Generator

from httpx import Request, Response, post

from ..common.server_warnings import report_response_warnings
from .config_store import (
    ConfigUnreadableError,
    config_lock,
    read_workspace_credentials,
    save_workspace_tokens,
)
from .types import BlaxelAuth, CredentialsError, CredentialsType

logger = getLogger(__name__)

_path_locks: Dict[str, threading.Lock] = {}
_path_locks_guard = threading.Lock()


def _thread_lock_for(config_path: Path) -> threading.Lock:
    """One in-process lock per config file, shared by every DeviceMode using it."""
    key = str(config_path.resolve())
    with _path_locks_guard:
        return _path_locks.setdefault(key, threading.Lock())


def _token_lifetime(access_token: str | None) -> tuple[datetime, datetime]:
    """Return ``(issued, expires)`` of a JWT access token. Raises ValueError if unreadable."""
    parts = (access_token or "").split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT token format")
    try:
        claims_bytes = base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4))
        claims = json.loads(claims_bytes)
        expires = datetime.fromtimestamp(claims["exp"])
    except Exception as e:
        raise ValueError(f"Failed to decode/parse JWT claims: {str(e)}") from e
    iat = claims.get("iat")
    issued = datetime.fromtimestamp(iat) if iat else expires - timedelta(hours=1)
    return issued, expires


def _check_fresh(access_token: str | None) -> bool:
    """True while more than a fifth of the lifetime (and a minute) is left, like the CLI.
    Raises ValueError if the token is unreadable."""
    issued, expires = _token_lifetime(access_token)
    margin = max((expires - issued) / 5, timedelta(minutes=1))
    return datetime.now() + margin < expires


def _is_fresh(access_token: str | None) -> bool:
    try:
        return _check_fresh(access_token)
    except ValueError:
        return False


@dataclass
class DeviceLogin:
    """
    A dataclass representing a device login request.

    Attributes:
        client_id (str): The client ID for the device.
        scope (str): The scope of the authentication.
    """

    client_id: str
    scope: str


@dataclass
class DeviceLoginResponse:
    """
    A dataclass representing the response from a device login request.

    Attributes:
        client_id (str): The client ID associated with the device login.
        device_code (str): The device code for authentication.
        user_code (str): The user code for completing authentication.
        expires_in (int): Time in seconds until the device code expires.
        interval (int): Polling interval in seconds.
        verification_uri (str): URI for user to verify device login.
        verification_uri_complete (str): Complete URI including the user code for verification.
    """

    client_id: str
    device_code: str
    user_code: str
    expires_in: int
    interval: int
    verification_uri: str
    verification_uri_complete: str


@dataclass
class DeviceLoginFinalizeRequest:
    """
    A dataclass representing a device login finalize request.

    Attributes:
        grant_type (str): The type of grant being requested.
        client_id (str): The client ID for finalizing the device login.
        device_code (str): The device code to finalize login.
    """

    grant_type: str
    client_id: str
    device_code: str


@dataclass
class DeviceLoginFinalizeResponse:
    access_token: str
    expires_in: int | None
    refresh_token: str | None = None
    token_type: str = "Bearer"


class DeviceMode(BlaxelAuth):
    """
    DeviceMode auth that authenticates requests using a device code.

    When ``config_path`` is set (credentials loaded from ``~/.blaxel/config.yaml``),
    refreshes are serialized with the CLI and other SDKs through ``<config>.lock``,
    tokens saved by another process are reused, and rotated tokens are written back.
    """

    def __init__(
        self,
        credentials: CredentialsType,
        workspace_name: str,
        base_url: str,
        config_path: Path | None = None,
    ):
        super().__init__(credentials, workspace_name, base_url)
        self.config_path = config_path
        # Refresh token the file held when last read or written; credentials start from it.
        self._file_refresh_token = credentials.refresh_token
        self._rejected_refresh_token: str | None = None
        self._refresh_lock = (
            _thread_lock_for(config_path) if config_path is not None else threading.Lock()
        )

    def get_headers(self) -> Dict[str, str]:
        """
        Retrieves the authentication headers containing the Bearer token and workspace information.

        Returns:
            Dict[str, str]: A dictionary of headers with Bearer token and workspace.

        Raises:
            Exception: If token refresh fails.
        """
        workspace = self._ensure_workspace()
        err = self.refresh_if_needed()
        if err:
            raise err
        return {
            "Authorization": f"Bearer {self.credentials.access_token}",
            "X-Blaxel-Workspace": workspace,
        }

    def _needs_refresh(self) -> bool:
        """True once less than a fifth of the token's lifetime is left. Raises ValueError."""
        return not _check_fresh(self.credentials.access_token)

    def refresh_if_needed(self) -> Exception | None:
        """
        Checks if the Bearer token needs to be refreshed and performs the refresh if necessary.

        Returns:
            Exception | None: An exception if refreshing fails, otherwise None.
        """
        try:
            needs_refresh = self._needs_refresh()
        except ValueError as e:
            return Exception(str(e))
        if needs_refresh:
            return self.do_refresh()
        return None

    def _apply_headers(self, request: Request) -> None:
        request.headers["Authorization"] = f"Bearer {self.credentials.access_token}"
        request.headers["X-Blaxel-Workspace"] = self._ensure_workspace()

    def auth_flow(self, request: Request) -> Generator[Request, Response, None]:
        """
        Processes the authentication flow by ensuring the Bearer token is valid and adding necessary headers.

        Parameters:
            request (Request): The HTTP request to authenticate.

        Yields:
            Request: The authenticated request.

        Raises:
            CredentialsError: If the session was revoked or expired and needs `bl login`.
        """
        self._ensure_workspace()
        err = self.refresh_if_needed()
        if isinstance(err, CredentialsError):
            raise err
        self._apply_headers(request)
        yield request

    async def async_auth_flow(self, request: Request) -> AsyncGenerator[Request, Response]:
        """Async variant of ``auth_flow``: the refresh runs in a worker thread so the
        blocking locks and HTTP call never stall the event loop."""
        import anyio.to_thread

        self._ensure_workspace()
        err = await anyio.to_thread.run_sync(self.refresh_if_needed)
        if isinstance(err, CredentialsError):
            raise err
        self._apply_headers(request)
        yield request

    def _adopt_stored_credentials(self, config_path: Path) -> bool:
        """Take newer tokens another process saved. Returns True if no refresh is needed."""
        stored = read_workspace_credentials(config_path, self.workspace_name)
        if not stored:
            return False
        stored_refresh = stored.get("refresh_token")
        stored_access = stored.get("access_token")
        # Compare with the last file value, not memory: after a failed write the file is
        # older than memory, and redeeming its consumed token would revoke our successor.
        changed = stored_refresh != self._file_refresh_token
        self._file_refresh_token = stored_refresh
        if changed and stored_refresh and stored_refresh != self.credentials.refresh_token:
            self.credentials = CredentialsType(
                access_token=stored_access,
                refresh_token=stored_refresh,
                expires_in=stored.get("expires_in"),
                device_code=stored.get("device_code") or self.credentials.device_code,
                workspace=self.credentials.workspace,
            )
        elif stored_access and stored_access != self.credentials.access_token:
            if _is_fresh(stored_access):
                self.credentials = self.credentials.model_copy(
                    update={"access_token": stored_access, "expires_in": stored.get("expires_in")}
                )
        return _is_fresh(self.credentials.access_token)

    def do_refresh(self) -> Exception | None:
        """
        Performs the token refresh using the refresh token.

        Returns:
            Exception | None: A CredentialsError if the refresh token was rejected
            (revoked, reused or expired), another exception if refreshing failed
            for a different reason, otherwise None.
        """
        with self._refresh_lock:
            if self.config_path is None:
                if _is_fresh(self.credentials.access_token):
                    return None  # another thread refreshed while we waited
                return self._redeem_refresh_token()
            with config_lock(self.config_path):
                try:
                    if self._adopt_stored_credentials(self.config_path):
                        return None
                except ConfigUnreadableError as e:
                    return Exception(f"Not refreshing the Blaxel login: {e}")
                return self._redeem_refresh_token()

    def _redeem_refresh_token(self) -> Exception | None:
        sent_refresh_token = self.credentials.refresh_token
        if not sent_refresh_token:
            return Exception("No refresh token to refresh")
        if sent_refresh_token == self._rejected_refresh_token:
            return _session_expired_error()
        file_refresh_token = self._file_refresh_token

        refresh_data = {
            "grant_type": "refresh_token",
            "refresh_token": sent_refresh_token,
            "device_code": self.credentials.device_code,
            "client_id": "blaxel",
        }
        try:
            response = post(
                f"{self.base_url}/oauth/token",
                json=refresh_data,
                headers={"Content-Type": "application/json"},
            )
        except Exception as e:
            return Exception(f"Failed to refresh token: {str(e)}")
        report_response_warnings(response)

        if response.status_code in (400, 401) or _is_invalid_grant(response):
            self._rejected_refresh_token = sent_refresh_token
            return _session_expired_error()
        try:
            response.raise_for_status()
            body = response.json()
            finalize_response = DeviceLoginFinalizeResponse(
                access_token=body["access_token"],
                expires_in=body.get("expires_in"),
                refresh_token=body.get("refresh_token"),
            )
        except Exception as e:
            return Exception(f"Failed to refresh token: {str(e)}")

        # Servers that do not rotate return no refresh_token (or the same one).
        new_refresh_token = finalize_response.refresh_token or sent_refresh_token
        self.credentials = CredentialsType(
            access_token=finalize_response.access_token,
            refresh_token=new_refresh_token,
            expires_in=finalize_response.expires_in,
            device_code=self.credentials.device_code,
            workspace=self.credentials.workspace,
        )
        if self.config_path is not None and save_workspace_tokens(
            self.config_path,
            self.workspace_name,
            finalize_response.access_token,
            new_refresh_token,
            finalize_response.expires_in,
            expected_refresh_token=file_refresh_token,
        ):
            self._file_refresh_token = new_refresh_token
        return None

    @property
    def token(self):
        err = self.refresh_if_needed()
        if isinstance(err, CredentialsError):
            raise err
        return self.credentials.access_token


def _session_expired_error() -> CredentialsError:
    return CredentialsError(
        "Your Blaxel session has expired or was revoked. Run `bl login` to authenticate again."
    )


def _is_invalid_grant(response: Response) -> bool:
    try:
        body = response.json()
    except Exception:
        return False
    return isinstance(body, dict) and body.get("error") == "invalid_grant"
