"""
Read and update device-mode tokens in the shared ``~/.blaxel/config.yaml``.

The CLI, MCP bridge and SDKs share one refresh token through this file. When the
server rotates refresh tokens, every client must save the new token and must not
redeem the same token concurrently. This module provides the cross-process lock
(``<config>.lock``, the O_EXCL protocol shared with the CLI and other SDKs) and an
atomic write that changes only the token lines of one workspace.
"""

import json
import os
import re
import tempfile
import time
from contextlib import contextmanager
from logging import getLogger
from pathlib import Path
from typing import Any, Dict, Iterator

import yaml

logger = getLogger(__name__)

LOCK_TIMEOUT_SECONDS = 10.0
LOCK_STALE_SECONDS = 30.0
LOCK_POLL_SECONDS = 0.05
READ_ATTEMPTS = 11
READ_RETRY_SECONDS = 0.05

_TOKEN_KEYS = ("access_token", "refresh_token", "expires_in")
_PLAIN_SCALAR = re.compile(r"^[A-Za-z0-9._~+/=-]+$")


class ConfigUnreadableError(Exception):
    """The config file exists but stayed empty or unparsable (a writer may be mid-write)."""


def default_config_path() -> Path:
    return Path.home() / ".blaxel" / "config.yaml"


@contextmanager
def config_lock(
    config_path: Path,
    timeout: float = LOCK_TIMEOUT_SECONDS,
    stale_after: float = LOCK_STALE_SECONDS,
) -> Iterator[bool]:
    """Hold ``<config_path>.lock`` exclusively. Yields False if it timed out.

    On timeout the caller continues without the lock: it still re-reads the config,
    and the server returns the same successor for a reuse inside its grace window.
    """
    lock_path = Path(f"{config_path}.lock")
    owner = None
    deadline = time.monotonic() + timeout
    while True:
        try:
            fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            try:
                if time.time() - lock_path.stat().st_mtime > stale_after:
                    lock_path.unlink()
                    continue
            except FileNotFoundError:
                continue
            except OSError:
                pass
            if time.monotonic() >= deadline:
                logger.warning("Timed out waiting for %s; refreshing without the lock", lock_path)
                break
            time.sleep(LOCK_POLL_SECONDS)
            continue
        except OSError as e:
            # Read-only home or similar: locking is best-effort.
            logger.debug("Cannot create %s: %s", lock_path, e)
            break
        owner = f"{os.getpid()} {int(time.time() * 1000)}\n"
        try:
            os.write(fd, owner.encode())
        finally:
            os.close(fd)
        break

    try:
        yield owner is not None
    finally:
        if owner is not None:
            try:
                if lock_path.read_text() == owner:
                    lock_path.unlink()
            except OSError:
                pass


def _parse(text: str | None) -> Dict[str, Any] | None:
    if not text or not text.strip():
        return None
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def _find_workspace(config: Dict[str, Any], workspace: str) -> Dict[str, Any] | None:
    for ws in config.get("workspaces") or []:
        if isinstance(ws, dict) and ws.get("name") == workspace:
            return ws
    return None


def read_workspace_credentials(config_path: Path, workspace: str) -> Dict[str, Any] | None:
    """Return the ``credentials`` mapping stored for ``workspace``, or None if the file
    or workspace is absent.

    Older CLIs write the file in place, so an empty or unparsable file is read again for
    about half a second; if it stays that way, ConfigUnreadableError is raised, because
    redeeming the token held in memory instead could reuse one already rotated.
    """
    for attempt in range(READ_ATTEMPTS):
        try:
            text = config_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        except OSError:
            text = None
        config = _parse(text)
        if config is not None:
            ws = _find_workspace(config, workspace)
            creds = ws.get("credentials") if ws else None
            return creds if isinstance(creds, dict) else None
        if attempt < READ_ATTEMPTS - 1:
            time.sleep(READ_RETRY_SECONDS)
    raise ConfigUnreadableError(f"{config_path} is empty or cannot be parsed")


def _yaml_scalar(value: Any) -> str:
    if isinstance(value, int):
        return str(value)
    text = str(value)
    if _PLAIN_SCALAR.match(text) and yaml.safe_load(text) == text:
        return text
    return json.dumps(text)


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _edit_token_lines(text: str, workspace: str, tokens: Dict[str, Any]) -> str | None:
    """Rewrite only the token lines of ``workspace``; None if the layout is unexpected."""
    lines = text.splitlines(keepends=True)
    newline = "\r\n" if lines and lines[0].endswith("\r\n") else "\n"
    name_re = re.compile(r"^(\s*)-(\s+)name:\s*(.*?)\s*$")

    start = None
    child_indent = 0
    for i, line in enumerate(lines):
        m = name_re.match(line.rstrip("\r\n"))
        if not m:
            continue
        try:
            name = yaml.safe_load(m.group(3)) if m.group(3) else None
        except yaml.YAMLError:
            continue
        if name == workspace:
            start = i
            child_indent = len(m.group(1)) + 1 + len(m.group(2))
            break
    if start is None:
        return None

    end = len(lines)
    for j in range(start + 1, len(lines)):
        stripped = lines[j].strip()
        if stripped and not stripped.startswith("#") and _indent(lines[j]) < child_indent:
            end = j
            break

    creds_idx = None
    for j in range(start + 1, end):
        if _indent(lines[j]) == child_indent and lines[j].strip() == "credentials:":
            creds_idx = j
            break
    if creds_idx is None:
        return None

    creds_end = end
    for j in range(creds_idx + 1, end):
        stripped = lines[j].strip()
        if stripped and not stripped.startswith("#") and _indent(lines[j]) <= child_indent:
            creds_end = j
            break
    body = [j for j in range(creds_idx + 1, creds_end) if lines[j].strip()]
    key_indent = _indent(lines[body[0]]) if body else child_indent + 2

    missing = []
    for key in _TOKEN_KEYS:
        new_line = f"{' ' * key_indent}{key}: {_yaml_scalar(tokens[key])}{newline}"
        for j in body:
            if _indent(lines[j]) == key_indent and lines[j].strip().startswith(f"{key}:"):
                lines[j] = new_line
                break
        else:
            missing.append(new_line)
    lines[creds_idx + 1 : creds_idx + 1] = missing
    return "".join(lines)


def save_workspace_tokens(
    config_path: Path,
    workspace: str,
    access_token: str,
    refresh_token: str,
    expires_in: int | None,
    expected_refresh_token: str | None = None,
) -> bool:
    """Atomically store new tokens for ``workspace``. Returns False if nothing was written.

    The write is skipped when the file's refresh token is no longer
    ``expected_refresh_token`` (the one this client read before redeeming): another
    login or refresh replaced it meanwhile, and overwriting it could save a spent token.
    A symlinked config is updated through the link.
    """
    target = Path(os.path.realpath(config_path))
    try:
        original = target.read_text(encoding="utf-8")
    except OSError as e:
        logger.warning("Cannot read %s to save refreshed tokens: %s", config_path, e)
        return False
    before = _parse(original)
    before_ws = _find_workspace(before, workspace) if before is not None else None
    if before is None or before_ws is None:
        return False
    current = (before_ws.get("credentials") or {}).get("refresh_token")
    if current != expected_refresh_token:
        logger.info("Blaxel login changed in %s while refreshing; not saving", config_path)
        return False

    tokens = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_in": expires_in or 0,
    }
    expected = json.loads(json.dumps(before))
    expected_ws = _find_workspace(expected, workspace) or {}
    expected_ws.setdefault("credentials", {}).update(tokens)

    updated = _edit_token_lines(original, workspace, tokens)
    if updated is None or yaml.safe_load(updated) != expected:
        # Unexpected layout: fall back to a full re-serialization of the same data.
        updated = yaml.safe_dump(expected, sort_keys=False, default_flow_style=False)

    tmp_name = None
    try:
        fd, tmp_name = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(updated)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_name, 0o600)
        os.replace(tmp_name, target)
    except OSError as e:
        logger.warning("Cannot save refreshed tokens to %s: %s", config_path, e)
        if tmp_name is not None:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
        return False
    return True
