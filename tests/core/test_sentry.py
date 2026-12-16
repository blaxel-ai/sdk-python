"""Tests for the lightweight Sentry error boundary and import filtering.

The SDK reports exceptions only when they reach a last-chance runtime boundary and
originate in the installed ``blaxel`` package. Expected optional-integration import
failures remain filtered even when they are unhandled.
"""

import asyncio
import gc
import json
import sys
import threading
import time
import weakref
from queue import Queue
from types import SimpleNamespace
from typing import Any, cast

import httpx
import pytest
import requests

import blaxel
import blaxel.core.common.sentry as sentry
from blaxel.core.authentication.types import CredentialsError
from blaxel.core.client import Client, errors
from blaxel.core.client.api.jobs.create_job_execution import _parse_response
from blaxel.core.common.sentry import (
    _OPTIONAL_INTEGRATION_ENTRYPOINT_MODULES,
    _is_optional_dependency_error,
    _is_server_response_error,
    _missing_module_name,
)
from blaxel.core.errors import BlaxelError
from blaxel.core.jobs import bl_start_job
from blaxel.core.sandbox.types import ResponseError


def _raise_in_file(filename: str, code: str, namespace=None) -> BaseException:
    """Execute ``code`` as if it lived in ``filename`` and return the exception."""
    try:
        exec(compile(code, filename, "exec"), namespace or {})
    except BaseException as error:  # noqa: BLE001 - tests need the raised object
        return error
    raise AssertionError("code did not raise")


def _define_in_file(filename: str, code: str) -> dict:
    namespace: dict = {}
    exec(compile(code, filename, "exec"), namespace)
    return namespace


def _sdk_filename(relative_path: str) -> str:
    return str(sentry._SDK_PACKAGE_ROOT / relative_path)


def _raise_in_sdk(relative_path: str, code: str) -> BaseException:
    return _raise_in_file(_sdk_filename(relative_path), code)


def _raise_provider_error_through_sdk(
    status_code: int = 404,
    *,
    wrapper_path: str = "langgraph/model.py",
    on_response: bool = False,
) -> BaseException:
    """Build a provider HTTP error that unwinds through an SDK wrapper frame.

    Mirrors SDK-PYTHON-11Z: a provider client raises an HTTP status error (e.g. a
    404 for an unavailable model) that propagates through a thin SDK model wrapper
    without the SDK raising it. When ``on_response`` is set the status lives on an
    attached ``response`` object, as the anthropic/openai clients do.
    """
    if on_response:
        provider_source = """
class NotFoundError(Exception):
    def __init__(self, status_code):
        super().__init__("model not found")
        self.response = type("Response", (), {"status_code": status_code})()

def request(status_code):
    raise NotFoundError(status_code)
"""
    else:
        provider_source = """
class NotFoundError(Exception):
    def __init__(self, status_code):
        super().__init__("model not found")
        self.status_code = status_code

def request(status_code):
    raise NotFoundError(status_code)
"""
    provider = _define_in_file(
        "/tmp/site-packages/anthropic/_base_client.py",
        provider_source,
    )
    wrapper = _define_in_file(
        _sdk_filename(wrapper_path),
        "def ainvoke(request, status_code):\n    return request(status_code)",
    )
    return _raise_in_file(
        "/tmp/customer/app.py",
        "ainvoke(request, status_code)",
        {
            "ainvoke": wrapper["ainvoke"],
            "request": provider["request"],
            "status_code": status_code,
        },
    )


def _exception_group_leaves(error: BaseException) -> list[BaseException]:
    if isinstance(error, sentry._EXCEPTION_GROUP_TYPES):
        leaves = []
        for child in getattr(error, "exceptions"):
            leaves.extend(_exception_group_leaves(child))
        return leaves
    return [error]


def _wait_for_background_capture() -> None:
    deadline = time.monotonic() + 1
    while time.monotonic() < deadline:
        if sentry._background_capture_queue.unfinished_tasks == 0:
            return
        time.sleep(0.01)
    raise AssertionError("background capture did not finish")


@pytest.fixture
def installed_sentry_hooks(monkeypatch):
    """Install all last-chance hooks with in-memory capture and chain recorders."""
    captured = []
    main_hook_calls = []
    thread_hook_calls = []
    unraisable_hook_calls = []
    asyncio_hook_calls = []
    previous_trace = sys.gettrace()
    previous_thread_trace = threading.gettrace()

    def main_hook(exc_type, exc_value, exc_tb):
        main_hook_calls.append((exc_type, exc_value, exc_tb))

    def thread_hook(args):
        thread_hook_calls.append(args)

    def unraisable_hook(args):
        unraisable_hook_calls.append(args)

    def asyncio_hook(loop, context):
        asyncio_hook_calls.append((loop, context))

    def capture(exception, mechanism_type="generic"):
        captured.append((exception, mechanism_type))

    monkeypatch.setattr(blaxel, "__sentry_dsn__", "https://public@example.com/1")
    monkeypatch.setenv("BL_ENV", "prod")
    monkeypatch.setattr(sys, "excepthook", main_hook)
    monkeypatch.setattr(threading, "excepthook", thread_hook)
    monkeypatch.setattr(sys, "unraisablehook", unraisable_hook)
    monkeypatch.setattr(asyncio.BaseEventLoop, "call_exception_handler", asyncio_hook)
    monkeypatch.setattr(sentry.atexit, "register", lambda _callback: None)
    monkeypatch.setattr(sentry, "capture_exception", capture)
    monkeypatch.setattr(sentry, "_handlers_registered", False)
    monkeypatch.setattr(sentry, "_sentry_initialized", False)
    monkeypatch.setattr(sentry, "_sentry_config", None)
    monkeypatch.setattr(sentry, "_original_excepthook", None)
    monkeypatch.setattr(sentry, "_original_threading_excepthook", None)
    monkeypatch.setattr(sentry, "_original_unraisablehook", None)
    monkeypatch.setattr(sentry, "_original_asyncio_call_exception_handler", None)
    monkeypatch.setattr(sentry, "_background_worker_init_lock", threading.Lock())
    monkeypatch.setattr(sentry, "_handler_registration_lock", threading.Lock())
    monkeypatch.setattr(
        sentry,
        "_background_capture_queue",
        Queue(maxsize=sentry._MAX_CAPTURE_EVENTS),
    )
    monkeypatch.setattr(sentry, "_background_capture_thread", None)

    try:
        sentry.init_sentry()
        yield SimpleNamespace(
            captured=captured,
            main_hook=main_hook,
            main_hook_calls=main_hook_calls,
            thread_hook=thread_hook,
            thread_hook_calls=thread_hook_calls,
            unraisable_hook=unraisable_hook,
            unraisable_hook_calls=unraisable_hook_calls,
            asyncio_hook=asyncio_hook,
            asyncio_hook_calls=asyncio_hook_calls,
            previous_trace=previous_trace,
            previous_thread_trace=previous_thread_trace,
        )
    finally:
        sentry._stop_background_capture_worker()
        sys.settrace(previous_trace)
        threading.settrace(previous_thread_trace)


class TestUnhandledExceptionHooks:
    def test_init_replaces_last_chance_hooks_without_enabling_tracing(self, installed_sentry_hooks):
        hooks = installed_sentry_hooks

        assert sys.excepthook is sentry._blaxel_excepthook
        assert threading.excepthook is sentry._blaxel_threading_excepthook
        assert sys.unraisablehook is sentry._blaxel_unraisablehook
        assert (
            asyncio.BaseEventLoop.call_exception_handler
            is sentry._blaxel_asyncio_call_exception_handler
        )
        assert sentry._original_excepthook is hooks.main_hook
        assert sentry._original_threading_excepthook is hooks.thread_hook
        assert sentry._original_unraisablehook is hooks.unraisable_hook
        assert sentry._original_asyncio_call_exception_handler is hooks.asyncio_hook
        assert sys.gettrace() is hooks.previous_trace
        assert threading.gettrace() is hooks.previous_thread_trace

    def test_repeated_init_does_not_wrap_or_replace_original_hooks(self, installed_sentry_hooks):
        hooks = installed_sentry_hooks

        sentry.init_sentry()

        assert sentry._original_excepthook is hooks.main_hook
        assert sentry._original_threading_excepthook is hooks.thread_hook
        assert sentry._original_unraisablehook is hooks.unraisable_hook
        assert sentry._original_asyncio_call_exception_handler is hooks.asyncio_hook
        assert sys.excepthook is sentry._blaxel_excepthook
        assert threading.excepthook is sentry._blaxel_threading_excepthook
        assert sys.unraisablehook is sentry._blaxel_unraisablehook

    def test_concurrent_init_preserves_original_hooks(self, installed_sentry_hooks, monkeypatch):
        hooks = installed_sentry_hooks
        starts = []
        counter_lock = threading.Lock()

        def slow_worker_start():
            with counter_lock:
                starts.append(True)
            time.sleep(0.05)

        sys.excepthook = hooks.main_hook
        threading.excepthook = hooks.thread_hook
        sys.unraisablehook = hooks.unraisable_hook
        asyncio.BaseEventLoop.call_exception_handler = hooks.asyncio_hook
        sentry._handlers_registered = False
        sentry._original_excepthook = None
        sentry._original_threading_excepthook = None
        sentry._original_unraisablehook = None
        sentry._original_asyncio_call_exception_handler = None
        monkeypatch.setattr(sentry, "_start_background_capture_worker", slow_worker_start)

        callers = [threading.Thread(target=sentry.init_sentry) for _ in range(4)]
        for caller in callers:
            caller.start()
        for caller in callers:
            caller.join()

        assert len(starts) == 1
        assert sentry._original_excepthook is hooks.main_hook
        assert sentry._original_threading_excepthook is hooks.thread_hook
        assert sentry._original_unraisablehook is hooks.unraisable_hook
        assert sentry._original_asyncio_call_exception_handler is hooks.asyncio_hook

    def test_handled_job_404_is_not_captured(self, installed_sentry_hooks):
        """Regression for SDK-PYTHON-DB: callers may handle a missing job."""
        namespace = {
            "Client": Client,
            "errors": errors,
            "httpx": httpx,
            "_parse_response": _parse_response,
        }
        exec(
            compile(
                """
try:
    _parse_response(
        client=Client(base_url="https://api.blaxel.ai"),
        response=httpx.Response(
            404,
            content=b'{"code":404,"error":"Job not found"}',
        ),
    )
except errors.UnexpectedStatus as exc:
    handled_status = exc.status_code
""",
                "/tmp/customer/job_reproduction.py",
                "exec",
            ),
            namespace,
        )

        assert namespace["handled_status"] == 404
        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == []

    def test_unhandled_provider_http_error_through_wrapper_is_not_captured(
        self, installed_sentry_hooks
    ):
        """Regression for SDK-PYTHON-11Z: a provider 404 (e.g. an unavailable model)
        unwinds through the SDK model wrapper, but is a user/provider problem rather
        than an SDK defect and must not be reported."""
        exc = _raise_provider_error_through_sdk(404)

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_http_response_error_is_not_captured(self, installed_sentry_hooks):
        """Regression for SDK-PYTHON-143: an uncaught HTTP 403 the server returned is a
        typed API response the caller failed to handle, not a defect in the SDK."""
        exc = _raise_in_sdk(
            "core/client/api/compute/get_sandbox.py",
            "from blaxel.core.client.errors import UnexpectedStatus\n"
            'raise UnexpectedStatus(403, b\'{"error": "Forbidden"}\', {})',
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_sdk_raised_http_error_is_still_captured(self, installed_sentry_hooks):
        """An HTTP status error the SDK itself raises (e.g. the generated client's
        UnexpectedStatus) is a genuine SDK failure and stays reportable."""
        exc = _raise_in_sdk(
            "core/client/api/jobs/create_job_execution.py",
            """
class UnexpectedStatus(Exception):
    def __init__(self):
        super().__init__("unexpected status")
        self.status_code = 502

raise UnexpectedStatus()
""",
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == [(exc, "excepthook")]
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_typed_status_errors_are_not_captured(self, installed_sentry_hooks):
        """Conflict, rate-limit, and other typed Blaxel API errors are server responses."""
        conflict = _raise_in_sdk(
            "core/client/api/compute/create_sandbox.py",
            "from blaxel.core.client.errors import ConflictError\n"
            'raise ConflictError(409, b\'{"error": "exists"}\', {})',
        )
        rate_limited = _raise_in_sdk(
            "core/client/api/compute/create_sandbox.py",
            "from blaxel.core.client.errors import RateLimitError\n"
            'raise RateLimitError(429, b\'{"error": "slow down"}\', {"retry-after": "1"})',
        )

        for exc in (conflict, rate_limited):
            sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []

    def test_unhandled_sdk_bug_is_still_captured_alongside_the_http_filter(
        self, installed_sentry_hooks
    ):
        """Anti-over-suppression: a genuine SDK defect is not a BlaxelError and reports."""
        exc = _raise_in_sdk("core/broken.py", "raise KeyError('metadata')")

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == [(exc, "excepthook")]

    def test_unhandled_sdk_exception_is_captured_and_chained(self, installed_sentry_hooks):
        exc = _raise_in_sdk("core/broken.py", "raise RuntimeError('sdk failure')")

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == [(exc, "excepthook")]
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_credentials_error_is_not_captured(self, installed_sentry_hooks):
        """Regression for SDK-PYTHON-146: a missing/revoked-credentials error is a
        user configuration problem, not an SDK defect, so it must not reach Sentry
        even though it is raised from SDK code and reaches the excepthook unhandled.
        """
        exc = _raise_in_file(
            _sdk_filename("core/authentication/types.py"),
            "raise CredentialsError('No Blaxel credentials found.')",
            {"CredentialsError": CredentialsError},
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_other_auth_failure_is_still_captured(self, installed_sentry_hooks):
        """Only CredentialsError is skipped: a real fault in the auth code still reports."""
        exc = _raise_in_sdk(
            "core/authentication/clientcredentials.py",
            "raise RuntimeError('unexpected token parsing failure')",
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == [(exc, "excepthook")]

    def test_actual_worker_thread_failure_is_captured_and_chained(self, installed_sentry_hooks):
        namespace = _define_in_file(
            _sdk_filename("core/worker.py"),
            "def fail():\n    raise RuntimeError('thread failure')",
        )

        thread = threading.Thread(target=namespace["fail"])
        thread.start()
        thread.join()
        _wait_for_background_capture()

        captured_exception, mechanism = installed_sentry_hooks.captured[0]
        assert str(captured_exception) == "thread failure"
        assert mechanism == "threading"
        assert installed_sentry_hooks.thread_hook_calls[0].exc_value is captured_exception

    @pytest.mark.asyncio
    async def test_abandoned_asyncio_task_failure_is_captured_and_chained(
        self, installed_sentry_hooks
    ):
        namespace = _define_in_file(
            _sdk_filename("core/background.py"),
            """
raised = []
async def fail():
    error = RuntimeError('async task failure')
    raised.append(error)
    raise error
""",
        )

        task = asyncio.create_task(namespace["fail"]())
        await asyncio.sleep(0)
        assert task.done()
        expected_exception = namespace["raised"][0]
        del task
        gc.collect()
        await asyncio.sleep(0)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == [(expected_exception, "asyncio")]
        assert installed_sentry_hooks.asyncio_hook_calls
        assert installed_sentry_hooks.asyncio_hook_calls[0][1]["exception"] is expected_exception

    def test_asyncio_hook_chains_without_waiting_for_delivery(
        self, installed_sentry_hooks, monkeypatch
    ):
        exc = _raise_in_sdk("core/background.py", "raise RuntimeError('async failure')")
        started = threading.Event()
        release = threading.Event()
        loop = cast(asyncio.BaseEventLoop, asyncio.new_event_loop())
        context = {"exception": exc}

        def block_capture(_exc_value, _mechanism_type):
            started.set()
            release.wait(timeout=1)

        monkeypatch.setattr(sentry, "_capture_unhandled_exception_safely", block_capture)
        try:
            asyncio.BaseEventLoop.call_exception_handler(loop, context)
            assert started.wait(timeout=1)
            assert installed_sentry_hooks.asyncio_hook_calls == [(loop, context)]
        finally:
            release.set()
            _wait_for_background_capture()
            loop.close()

    def test_background_capture_queues_a_burst_without_blocking_hooks(
        self, installed_sentry_hooks, monkeypatch
    ):
        exceptions = [
            _raise_in_sdk("core/background.py", f"raise RuntimeError('failure {index}')")
            for index in range(3)
        ]
        first_started = threading.Event()
        release_first = threading.Event()
        captured = []

        def capture(exc_value, mechanism_type):
            captured.append((exc_value, mechanism_type))
            if len(captured) == 1:
                first_started.set()
                release_first.wait(timeout=1)

        monkeypatch.setattr(sentry, "_capture_unhandled_exception_safely", capture)

        sentry._capture_unhandled_exception_in_background(exceptions[0], "asyncio")
        assert first_started.wait(timeout=1)
        sentry._capture_unhandled_exception_in_background(exceptions[1], "asyncio")
        sentry._capture_unhandled_exception_in_background(exceptions[2], "asyncio")
        release_first.set()
        _wait_for_background_capture()

        assert captured == [(exception, "asyncio") for exception in exceptions]

    def test_background_worker_releases_delivered_exception(self, monkeypatch):
        class Payload:
            pass

        payload = Payload()
        payload_ref = weakref.ref(payload)
        exc = _raise_in_sdk("core/background.py", "raise RuntimeError('failure')")
        setattr(exc, "payload", payload)
        capture_queue = Queue()
        monkeypatch.setattr(
            sentry,
            "_capture_unhandled_exception_safely",
            lambda _exc, _mechanism: None,
        )
        worker = threading.Thread(
            target=sentry._drain_background_capture_queue,
            args=(capture_queue,),
            daemon=True,
        )
        worker.start()

        try:
            capture_queue.put((exc, "asyncio"))
            capture_queue.join()
            del exc
            del payload
            gc.collect()

            assert payload_ref() is None
        finally:
            capture_queue.put(sentry._BACKGROUND_CAPTURE_STOP)
            capture_queue.join()
            worker.join(timeout=1)

    def test_flush_timeout_does_not_wait_for_in_flight_delivery(
        self, installed_sentry_hooks, monkeypatch
    ):
        exc = _raise_in_sdk("core/slow_delivery.py", "raise RuntimeError('slow')")
        started = threading.Event()
        release = threading.Event()

        def slow_capture(_exc, _mechanism):
            started.set()
            release.wait(timeout=1)

        monkeypatch.setattr(sentry, "capture_exception", slow_capture)
        sentry._capture_unhandled_exception_in_background(exc, "asyncio")
        assert started.wait(timeout=1)

        before = time.monotonic()
        sentry.flush_sentry(timeout=0.01)
        elapsed = time.monotonic() - before

        assert elapsed < 0.2
        release.set()
        _wait_for_background_capture()

    def test_background_thread_start_failure_is_contained(
        self, installed_sentry_hooks, monkeypatch
    ):
        exc = _raise_in_sdk("core/background.py", "raise RuntimeError('sdk failure')")

        class FailingThread:
            def __init__(self, **_kwargs):
                pass

            def is_alive(self):
                return False

            def start(self):
                raise RuntimeError("thread unavailable")

        sentry._stop_background_capture_worker()
        monkeypatch.setattr(
            sentry,
            "_background_capture_queue",
            Queue(maxsize=sentry._MAX_CAPTURE_EVENTS),
        )
        monkeypatch.setattr(sentry, "_background_capture_thread", None)
        monkeypatch.setattr(sentry.threading, "Thread", FailingThread)

        sentry._start_background_capture_worker()
        sentry._capture_unhandled_exception_in_background(exc, "asyncio")

        assert sentry._background_capture_queue.empty()
        assert sentry._background_capture_thread is None

    def test_actual_unraisable_failure_is_captured_and_chained(self, installed_sentry_hooks):
        namespace = _define_in_file(
            _sdk_filename("core/finalizer.py"),
            """
class BrokenFinalizer:
    def __del__(self):
        raise RuntimeError('unraisable sdk failure')
""",
        )

        instance = namespace["BrokenFinalizer"]()
        del instance
        gc.collect()
        _wait_for_background_capture()

        captured_exception, mechanism = installed_sentry_hooks.captured[0]
        assert str(captured_exception) == "unraisable sdk failure"
        assert mechanism == "unraisablehook"
        assert installed_sentry_hooks.unraisable_hook_calls[0].exc_value is captured_exception

    def test_unraisable_during_finalization_only_chains(self, installed_sentry_hooks, monkeypatch):
        exc = _raise_in_sdk("core/finalizer.py", "raise RuntimeError('late finalizer')")
        args = SimpleNamespace(exc_value=exc)
        monkeypatch.setattr(sys, "is_finalizing", lambda: True)

        sys.unraisablehook(cast(Any, args))

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.unraisable_hook_calls == [args]

    def test_unhandled_optional_import_is_filtered_and_chained(self, installed_sentry_hooks):
        exc = _raise_in_sdk(
            "openai/model.py",
            "raise ModuleNotFoundError(\"No module named 'agents'\", name='agents')",
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_optional_import_without_name_is_filtered_and_chained(
        self, installed_sentry_hooks
    ):
        """Regression for SDK-PYTHON-C9: a llama_index import failure raised from
        inside the optional integration must stay filtered even when the error
        carries no ``name`` attribute (so only its message identifies it)."""
        exc = _raise_in_sdk(
            "llamaindex/model.py",
            "raise ModuleNotFoundError(\"No module named 'llama_index'\")",
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_network_error_is_filtered_and_chained(self, installed_sentry_hooks):
        """Regression for SDK-PYTHON-13Z: transport drops are environmental, not SDK bugs."""
        exc = _raise_in_file(
            _sdk_filename("core/sandbox/default/process.py"),
            "raise httpx.ConnectError('All connection attempts failed')",
            {"httpx": httpx},
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_requests_connection_error_is_filtered_and_chained(
        self, installed_sentry_hooks
    ):
        """The job runner and the token request use requests, not httpx."""
        exc = _raise_in_file(
            _sdk_filename("core/jobs/__init__.py"),
            "raise requests.exceptions.ConnectionError(\"Failed to resolve 'api.blaxel.ai'\")",
            {"requests": requests},
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_unhandled_local_protocol_error_is_still_captured(self, installed_sentry_hooks):
        """A client-side protocol fault is a genuine SDK bug, unlike a transport drop."""
        exc = _raise_in_file(
            _sdk_filename("core/broken.py"),
            "raise httpx.LocalProtocolError('malformed request built by the SDK')",
            {"httpx": httpx},
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == [(exc, "excepthook")]
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_similar_application_path_is_not_treated_as_sdk(self, installed_sentry_hooks):
        exc = _raise_in_file(
            "/tmp/customer/blaxel/core/broken.py",
            "raise RuntimeError('application failure')",
        )

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_reporting_failures_are_swallowed_and_all_hooks_still_chain(
        self, installed_sentry_hooks, monkeypatch
    ):
        exc = _raise_in_sdk("core/broken.py", "raise RuntimeError('sdk failure')")
        thread_args = threading.ExceptHookArgs((type(exc), exc, exc.__traceback__, None))
        unraisable_args = SimpleNamespace(exc_value=exc)
        asyncio_context = {"message": "Task exception was never retrieved", "exception": exc}
        loop = cast(asyncio.BaseEventLoop, asyncio.new_event_loop())

        def fail_classification(_exc_value):
            raise RuntimeError("classification failed")

        monkeypatch.setattr(sentry, "_filter_reportable_exception", fail_classification)

        try:
            sys.excepthook(type(exc), exc, exc.__traceback__)
            _wait_for_background_capture()
            threading.excepthook(thread_args)
            sys.unraisablehook(cast(Any, unraisable_args))
            _wait_for_background_capture()
            asyncio.BaseEventLoop.call_exception_handler(loop, asyncio_context)
            _wait_for_background_capture()
        finally:
            loop.close()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]
        assert installed_sentry_hooks.thread_hook_calls == [thread_args]
        assert installed_sentry_hooks.unraisable_hook_calls == [unraisable_args]
        assert installed_sentry_hooks.asyncio_hook_calls == [(loop, asyncio_context)]

    @pytest.mark.skipif(
        not sentry._EXCEPTION_GROUP_TYPES,
        reason="Exception groups require Python 3.11 or the exceptiongroup backport",
    )
    def test_exception_group_preserves_every_reportable_sdk_leaf(self, installed_sentry_hooks):
        first_sdk_exc = _raise_in_sdk("core/broken.py", "raise RuntimeError('first sdk failure')")
        second_sdk_exc = _raise_in_sdk(
            "core/also_broken.py", "raise RuntimeError('second sdk failure')"
        )
        optional_exc = _raise_in_sdk(
            "openai/model.py",
            "raise ModuleNotFoundError(\"No module named 'agents'\", name='agents')",
        )
        group_type = sentry._EXCEPTION_GROUP_TYPES[0]
        nested_group = group_type("nested", [second_sdk_exc])
        group = group_type("task failures", [optional_exc, first_sdk_exc, nested_group])

        sys.excepthook(type(group), group, group.__traceback__)
        _wait_for_background_capture()

        assert len(installed_sentry_hooks.captured) == 1
        captured_group, mechanism = installed_sentry_hooks.captured[0]
        assert mechanism == "excepthook"
        assert isinstance(captured_group, sentry._EXCEPTION_GROUP_TYPES)
        assert getattr(captured_group, "message") == "task failures"
        assert _exception_group_leaves(captured_group) == [first_sdk_exc, second_sdk_exc]
        assert installed_sentry_hooks.main_hook_calls == [(type(group), group, group.__traceback__)]

        values = sentry._exception_values(captured_group, mechanism)
        assert [value["mechanism"]["exception_id"] for value in values] == [3, 2, 1, 0]
        assert values[-1]["value"] == "Unhandled SDK exception group (2 sub-exceptions)"
        assert values[-1]["mechanism"] == {
            "type": "excepthook",
            "handled": False,
            "exception_id": 0,
            "is_exception_group": True,
        }
        assert all(value["mechanism"]["handled"] is False for value in values)

    @pytest.mark.skipif(
        not sentry._EXCEPTION_GROUP_TYPES,
        reason="Exception groups require Python 3.11 or the exceptiongroup backport",
    )
    def test_optional_only_exception_group_is_filtered_in_thread(self, installed_sentry_hooks):
        optional_exc = _raise_in_sdk(
            "openai/model.py",
            "raise ModuleNotFoundError(\"No module named 'agents'\", name='agents')",
        )
        group_type = sentry._EXCEPTION_GROUP_TYPES[0]
        group = group_type("task failures", [optional_exc])
        args = threading.ExceptHookArgs((type(group), group, group.__traceback__, None))

        threading.excepthook(args)

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.thread_hook_calls == [args]

    @pytest.mark.skipif(
        not sentry._EXCEPTION_GROUP_TYPES,
        reason="Exception groups require Python 3.11 or the exceptiongroup backport",
    )
    def test_exception_group_filters_http_response_leaf_but_keeps_sdk_bug(
        self, installed_sentry_hooks
    ):
        http_exc = _raise_in_sdk(
            "core/client/api/compute/get_sandbox.py",
            "from blaxel.core.client.errors import UnexpectedStatus\n"
            "raise UnexpectedStatus(403, b'forbidden', {})",
        )
        bug_exc = _raise_in_sdk("core/broken.py", "raise RuntimeError('real sdk bug')")
        group_type = sentry._EXCEPTION_GROUP_TYPES[0]
        group = group_type("task failures", [http_exc, bug_exc])

        sys.excepthook(type(group), group, group.__traceback__)
        _wait_for_background_capture()

        assert len(installed_sentry_hooks.captured) == 1
        captured_group, _ = installed_sentry_hooks.captured[0]
        assert _exception_group_leaves(captured_group) == [bug_exc]


class TestResponseDecodeNoise:
    """SDK-PYTHON-12E: a non-JSON upstream body is not an SDK defect."""

    def test_unhandled_json_decode_error_is_filtered_and_chained(self, installed_sentry_hooks):
        exc = _raise_in_sdk(
            "core/sandbox/default/process.py",
            "import json\njson.loads('<<<not-json>>>')",
        )
        assert isinstance(exc, json.JSONDecodeError)

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_requests_style_json_decode_subclass_is_filtered(self, installed_sentry_hooks):
        """``requests.exceptions.JSONDecodeError`` subclasses ``json.JSONDecodeError``."""
        exc = _raise_in_sdk(
            "core/authentication/clientcredentials.py",
            "import json\n"
            "class RequestsStyleJSONDecodeError(json.JSONDecodeError):\n"
            "    pass\n"
            "raise RequestsStyleJSONDecodeError('Expecting value', 'doc', 0)",
        )
        assert isinstance(exc, json.JSONDecodeError)
        assert type(exc).__name__ == "RequestsStyleJSONDecodeError"

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    def test_plain_value_error_is_still_captured(self, installed_sentry_hooks):
        """Anti-over-suppression: a bare ValueError (e.g. SDK-PYTHON-12C's invalid
        enum) must stay reportable; only the JSONDecodeError subclass is noise."""
        exc = _raise_in_sdk(
            "core/client/models/model_runtime.py",
            "raise ValueError(\"'' is not a valid ModelRuntimeGeneration\")",
        )
        assert not isinstance(exc, json.JSONDecodeError)

        sys.excepthook(type(exc), exc, exc.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == [(exc, "excepthook")]
        assert installed_sentry_hooks.main_hook_calls == [(type(exc), exc, exc.__traceback__)]

    @pytest.mark.skipif(
        not sentry._EXCEPTION_GROUP_TYPES,
        reason="Exception groups require Python 3.11 or the exceptiongroup backport",
    )
    def test_exception_group_drops_json_decode_leaf_but_keeps_sdk_bug(self, installed_sentry_hooks):
        json_leaf = _raise_in_sdk(
            "core/sandbox/default/filesystem.py",
            "import json\njson.loads('<<<not-json>>>')",
        )
        sdk_bug = _raise_in_sdk("core/broken.py", "raise RuntimeError('sdk failure')")
        group_type = sentry._EXCEPTION_GROUP_TYPES[0]
        group = group_type("task failures", [json_leaf, sdk_bug])

        sys.excepthook(type(group), group, group.__traceback__)
        _wait_for_background_capture()

        assert len(installed_sentry_hooks.captured) == 1
        captured_group, mechanism = installed_sentry_hooks.captured[0]
        assert mechanism == "excepthook"
        assert _exception_group_leaves(captured_group) == [sdk_bug]
        assert installed_sentry_hooks.main_hook_calls == [(type(group), group, group.__traceback__)]


class TestUserCodeLauncherBoundary:
    """The job launcher runs user-provided job code in-process; user job errors that
    reach only the launcher SDK frame must not be attributed to the SDK.

    Regression for SDK-PYTHON-11S (a user MCP ``ExceptionGroup`` surfaced through
    ``BlJobWrapper.start``) and the related launcher misattribution class.
    """

    def _launcher_start(self):
        namespace = _define_in_file(
            _sdk_filename("core/jobs/__init__.py"),
            "def start(fn):\n    fn()",
        )
        return namespace["start"]

    def test_launcher_frame_is_not_an_sdk_origin_frame(self):
        launcher = _sdk_filename("core/jobs/__init__.py")

        assert sentry._is_sdk_origin_frame(launcher, "start") is False
        # A different function in the same launcher file is still SDK-origin.
        assert sentry._is_sdk_origin_frame(launcher, "get_arguments") is True
        # Application code that merely shares the launcher function name is not SDK.
        assert sentry._is_sdk_origin_frame("/blaxel/src/main.py", "start") is False

    def test_user_job_error_through_launcher_is_not_sdk_origin(self):
        start = self._launcher_start()

        def user_job():
            raise RuntimeError("user job failure")

        error = None
        try:
            start(user_job)
        except RuntimeError as exc:
            error = exc

        assert sentry._is_from_sdk(error) is False
        assert sentry._should_capture_unhandled_exception(type(error), error) is False

    def test_user_job_base_exception_through_launcher_is_not_captured(self, installed_sentry_hooks):
        """A non-ignored ``BaseException`` from user job code escapes the launcher's
        ``except Exception`` and reaches excepthook; it must not be reported."""
        start = self._launcher_start()

        class UserBaseError(BaseException):
            pass

        def user_job():
            raise UserBaseError("user job base failure")

        error = None
        try:
            start(user_job)
        except UserBaseError as exc:
            error = exc

        sys.excepthook(type(error), error, error.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []
        assert installed_sentry_hooks.main_hook_calls == [(type(error), error, error.__traceback__)]

    @pytest.mark.skipif(
        not sentry._EXCEPTION_GROUP_TYPES,
        reason="Exception groups require Python 3.11 or the exceptiongroup backport",
    )
    def test_user_job_exception_group_through_launcher_is_filtered(self):
        """SDK-PYTHON-11S: an MCP TaskGroup ``ExceptionGroup`` whose leaves are all
        third-party, reaching only the launcher SDK frame, is not reportable."""
        start = self._launcher_start()
        group_type = sentry._EXCEPTION_GROUP_TYPES[0]

        def user_job():
            leaf = RuntimeError("MCP streamable_http connection failed")
            raise group_type("unhandled errors in a TaskGroup (1 sub-exception)", [leaf])

        error = None
        try:
            start(user_job)
        except sentry._EXCEPTION_GROUP_TYPES as exc:
            error = exc

        assert sentry._is_from_sdk(error) is False
        assert sentry._contains_sdk_exception(error) is False
        assert sentry._filter_reportable_exception(error) is None

    def test_genuine_sdk_failure_reached_through_launcher_is_still_captured(self):
        """Anti-over-suppression: a real SDK frame below the launcher keeps origin."""
        start = self._launcher_start()
        sdk_namespace = _define_in_file(
            _sdk_filename("core/sandbox/default/sandbox.py"),
            "def create():\n    raise RuntimeError('genuine sdk failure')",
        )

        error = None
        try:
            start(sdk_namespace["create"])
        except RuntimeError as exc:
            error = exc

        assert sentry._is_from_sdk(error) is True
        assert sentry._should_capture_unhandled_exception(type(error), error) is True

    def test_real_bl_job_wrapper_start_user_error_is_not_captured(
        self, installed_sentry_hooks, monkeypatch
    ):
        """End-to-end through the real ``BlJobWrapper.start`` launcher."""
        monkeypatch.setattr(bl_start_job, "get_arguments", lambda: {})

        class UserBaseError(BaseException):
            pass

        def user_job():
            raise UserBaseError("user job base failure")

        error = None
        try:
            bl_start_job.start(user_job)
        except BaseException as exc:
            error = exc

        assert type(error) is UserBaseError
        sys.excepthook(type(error), error, error.__traceback__)
        _wait_for_background_capture()

        assert installed_sentry_hooks.captured == []


class TestSentryDelivery:
    def test_successful_delivery_is_not_duplicated_by_flush(self, monkeypatch):
        exc = _raise_in_sdk("core/delivery.py", "raise RuntimeError('delivery failure')")
        sent_events = []
        monkeypatch.setattr(sentry, "_sentry_initialized", True)
        monkeypatch.setattr(sentry, "_sentry_config", {"public_key": "key"})

        def send(event):
            sent_events.append(event)
            return True

        monkeypatch.setattr(sentry, "_send_to_sentry", send)

        sentry.capture_exception(exc, "excepthook")
        sentry.flush_sentry()

        assert len(sent_events) == 1

    def test_failed_delivery_is_best_effort_and_not_retried_during_flush(self, monkeypatch):
        exc = _raise_in_sdk("core/delivery.py", "raise RuntimeError('sentry unavailable')")
        sent_events = []

        def send(event):
            sent_events.append(event)
            return False

        monkeypatch.setattr(sentry, "_sentry_initialized", True)
        monkeypatch.setattr(sentry, "_sentry_config", {"public_key": "key"})
        monkeypatch.setattr(sentry, "_send_to_sentry", send)

        sentry.capture_exception(exc, "excepthook")
        sentry.flush_sentry()

        assert len(sent_events) == 1

    def test_distinct_occurrences_with_the_same_message_are_both_delivered(self, monkeypatch):
        first = _raise_in_sdk("core/repeated.py", "raise RuntimeError('same failure')")
        second = _raise_in_sdk("core/repeated.py", "raise RuntimeError('same failure')")
        sent_events = []

        def send(event):
            sent_events.append(event)
            return True

        monkeypatch.setattr(sentry, "_sentry_initialized", True)
        monkeypatch.setattr(sentry, "_sentry_config", {"public_key": "key"})
        monkeypatch.setattr(sentry, "_send_to_sentry", send)

        sentry.capture_exception(first, "excepthook")
        sentry.capture_exception(second, "excepthook")

        assert len(sent_events) == 2


class TestSentryPayloadPrivacy:
    def test_public_capture_rejects_application_exception(self, monkeypatch):
        exc = _raise_in_file(
            "/tmp/customer/blaxel/core/application.py",
            "raise RuntimeError('private application failure')",
        )
        sent_events = []
        monkeypatch.setattr(sentry, "_sentry_initialized", True)
        monkeypatch.setattr(sentry, "_sentry_config", {"public_key": "key"})
        monkeypatch.setattr(sentry, "_send_to_sentry", sent_events.append)

        sentry.capture_exception(exc)

        assert sent_events == []

    def test_event_contains_only_package_relative_sdk_frames(self):
        namespace = _define_in_file(
            _sdk_filename("core/private_failure.py"),
            "def fail():\n    raise RuntimeError('sdk failure')",
        )
        exc = _raise_in_file(
            "/tmp/customer/private/application.py",
            "fail()",
            {"fail": namespace["fail"]},
        )

        event = sentry._error_to_sentry_event(exc, "excepthook")
        frames = event["exception"]["values"][0]["stacktrace"]["frames"]

        assert frames
        assert all(frame["filename"].startswith("blaxel/") for frame in frames)
        assert all(not frame["filename"].startswith("/") for frame in frames)
        assert all("customer" not in frame["filename"] for frame in frames)
        exception_value = event["exception"]["values"][0]
        assert exception_value["value"] == "Unhandled SDK exception"
        assert "sdk failure" not in json.dumps(event)
        assert exception_value["mechanism"] == {
            "type": "excepthook",
            "handled": False,
        }

    def test_response_content_is_not_serialized(self):
        exc = _raise_in_file(
            "/tmp/customer/request.py",
            """
_parse_response(
    client=Client(base_url="https://api.blaxel.ai"),
    response=httpx.Response(
        404,
        content=b'{"error":"token=top-secret-customer-value"}',
    ),
)
""",
            {"Client": Client, "httpx": httpx, "_parse_response": _parse_response},
        )

        setattr(exc, "code", "CUSTOMER_SECRET")
        event = sentry._error_to_sentry_event(exc, "excepthook")
        serialized_event = json.dumps(event)

        assert "top-secret-customer-value" not in serialized_event
        assert "CUSTOMER_SECRET" not in serialized_event
        assert event["exception"]["values"][0]["value"] == ("Unhandled SDK exception (HTTP 404)")


class TestPassThroughProviderError:
    """Cover suppression of downstream provider/API errors surfacing via the SDK."""

    def test_status_code_on_exception_is_read(self):
        exc = _raise_provider_error_through_sdk(404)
        assert sentry._http_status_code(exc) == 404

    def test_status_code_on_response_is_read(self):
        exc = _raise_provider_error_through_sdk(429, on_response=True)
        assert sentry._http_status_code(exc) == 429

    def test_error_without_status_code_has_none(self):
        exc = _raise_in_sdk("core/broken.py", "raise RuntimeError('sdk failure')")
        assert sentry._http_status_code(exc) is None

    def test_boolean_status_code_is_not_treated_as_http(self):
        exc = RuntimeError("weird")
        setattr(exc, "status_code", True)
        assert sentry._http_status_code(exc) is None

    def test_provider_http_error_through_wrapper_is_pass_through(self):
        exc = _raise_provider_error_through_sdk(404)
        assert sentry._is_from_sdk(exc) is True
        assert sentry._was_raised_in_sdk(exc) is False
        assert sentry._is_pass_through_provider_error(exc) is True
        assert sentry._should_capture_unhandled_exception(type(exc), exc) is False

    def test_provider_http_error_through_any_integration_wrapper_is_pass_through(self):
        for wrapper_path in ("langgraph/model.py", "llamaindex/model.py", "openai/model.py"):
            exc = _raise_provider_error_through_sdk(404, wrapper_path=wrapper_path)
            assert sentry._is_pass_through_provider_error(exc) is True, wrapper_path

    def test_sdk_raised_http_error_is_not_pass_through(self):
        exc = _raise_in_sdk(
            "core/client/api/jobs/create_job_execution.py",
            """
class UnexpectedStatus(Exception):
    def __init__(self):
        super().__init__("bad gateway")
        self.status_code = 502

raise UnexpectedStatus()
""",
        )
        assert sentry._was_raised_in_sdk(exc) is True
        assert sentry._is_pass_through_provider_error(exc) is False
        assert sentry._should_capture_unhandled_exception(type(exc), exc) is True

    def test_non_http_error_through_wrapper_stays_reportable(self):
        """A crash without a server status is treated conservatively: it may be a
        genuine SDK bug, so it is not suppressed as a provider error."""
        provider = _define_in_file(
            "/tmp/site-packages/langchain_core/language_models.py",
            "def ainvoke():\n    raise ValueError('boom')",
        )
        wrapper = _define_in_file(
            _sdk_filename("langgraph/model.py"),
            "def ainvoke(inner):\n    return inner()",
        )
        exc = _raise_in_file(
            "/tmp/customer/app.py",
            "ainvoke(inner)",
            {"ainvoke": wrapper["ainvoke"], "inner": provider["ainvoke"]},
        )
        assert sentry._http_status_code(exc) is None
        assert sentry._is_pass_through_provider_error(exc) is False

    def test_application_provider_error_is_not_sdk_at_all(self):
        """A provider error that never touches an SDK frame is filtered upstream by
        the from-SDK check, independent of the pass-through classification."""
        provider = _define_in_file(
            "/tmp/site-packages/anthropic/_base_client.py",
            """
class NotFoundError(Exception):
    def __init__(self):
        super().__init__("model not found")
        self.status_code = 404

def request():
    raise NotFoundError()
""",
        )
        exc = _raise_in_file(
            "/tmp/customer/app.py",
            "request()",
            {"request": provider["request"]},
        )
        assert sentry._is_from_sdk(exc) is False
        assert sentry._should_capture_unhandled_exception(type(exc), exc) is False

    def test_pass_through_provider_error_value_is_privacy_safe(self):
        """The redacted event value still surfaces the HTTP status for triage."""
        exc = _raise_provider_error_through_sdk(404)
        event = sentry._error_to_sentry_event(exc, "excepthook")
        exception_value = event["exception"]["values"][0]
        assert exception_value["value"] == "Unhandled SDK exception (HTTP 404)"
        assert "model not found" not in json.dumps(event)


class TestNetworkErrorFiltering:
    """Transport/network failures are environmental noise, not SDK defects."""

    @pytest.mark.parametrize(
        "error",
        [
            httpx.ConnectError("All connection attempts failed"),
            httpx.ConnectTimeout("timed out"),
            httpx.ReadTimeout("timed out"),
            httpx.PoolTimeout("timed out"),
            httpx.ReadError("connection reset by peer"),
            httpx.WriteError("broken pipe"),
            httpx.RemoteProtocolError("GOAWAY received"),
            httpx.ProxyError("proxy refused"),
            requests.exceptions.ConnectionError("Failed to resolve 'api.blaxel.ai'"),
            requests.exceptions.ConnectTimeout("timed out"),
            requests.exceptions.ReadTimeout("timed out"),
            requests.exceptions.ProxyError("proxy refused"),
        ],
    )
    def test_transport_failures_are_not_sdk_failures(self, error):
        exc = _raise_in_file(
            _sdk_filename("core/sandbox/default/network.py"),
            "raise error",
            {"error": error},
        )
        assert sentry._should_capture_unhandled_exception(type(exc), exc) is False

    @pytest.mark.parametrize(
        "error",
        [
            httpx.LocalProtocolError("malformed request built by the SDK"),
            httpx.UnsupportedProtocol("unsupported scheme built by the SDK"),
            requests.exceptions.HTTPError("500 Server Error"),
        ],
    )
    def test_client_side_protocol_faults_are_still_sdk_failures(self, error):
        exc = _raise_in_file(
            _sdk_filename("core/broken.py"),
            "raise error",
            {"error": error},
        )
        assert sentry._should_capture_unhandled_exception(type(exc), exc) is True


class TestIsOptionalDependencyError:
    """Cover the import-error classification used to suppress Sentry noise."""

    def test_missing_integration_submodule_is_optional(self):
        exc = ModuleNotFoundError(
            "No module named 'blaxel.openai.model'", name="blaxel.openai.model"
        )
        assert _is_optional_dependency_error(type(exc), exc) is True

    def test_missing_livekit_submodule_is_optional(self):
        exc = ModuleNotFoundError(
            "No module named 'blaxel.livekit.model'", name="blaxel.livekit.model"
        )
        assert _is_optional_dependency_error(type(exc), exc) is True

    def test_each_optional_integration_package_is_covered(self):
        for package in _OPTIONAL_INTEGRATION_ENTRYPOINT_MODULES:
            exc = ModuleNotFoundError(f"No module named '{package}'", name=package)
            assert _is_optional_dependency_error(type(exc), exc) is True, package

    def test_each_optional_integration_entrypoint_module_is_covered(self):
        for package, entrypoints in _OPTIONAL_INTEGRATION_ENTRYPOINT_MODULES.items():
            for entrypoint in entrypoints:
                missing = f"{package}.{entrypoint}"
                exc = ModuleNotFoundError(f"No module named '{missing}'", name=missing)
                assert _is_optional_dependency_error(type(exc), exc) is True, missing

    def test_opentelemetry_dependency_is_optional(self):
        exc = ModuleNotFoundError("No module named 'opentelemetry'", name="opentelemetry")
        assert _is_optional_dependency_error(type(exc), exc) is True

    def test_missing_third_party_dep_while_loading_integration_is_optional(self):
        exc = _raise_in_sdk(
            "openai/model.py",
            "raise ModuleNotFoundError(\"No module named 'agents'\", name='agents')",
        )
        assert _is_optional_dependency_error(type(exc), exc) is True

    def test_missing_dep_without_name_while_loading_integration_is_optional(self):
        """Regression for SDK-PYTHON-C9: the missing module name is recovered from
        the message when the ImportError carries no ``name`` attribute."""
        exc = _raise_in_sdk(
            "llamaindex/model.py",
            "raise ModuleNotFoundError(\"No module named 'llama_index'\")",
        )
        assert getattr(exc, "name", None) is None
        assert _is_optional_dependency_error(type(exc), exc) is True

    def test_wrapped_import_error_without_name_while_loading_integration_is_optional(self):
        exc = _raise_in_sdk(
            "llamaindex/__init__.py",
            "raise ImportError(\"No module named 'llama_index'\")",
        )
        assert _is_optional_dependency_error(type(exc), exc) is True

    def test_missing_core_module_without_name_is_not_optional(self):
        """A genuine core packaging bug must still reach Sentry even when the
        import error drops its ``name`` (message is the only module hint)."""
        exc = _raise_in_sdk(
            "core/models/__init__.py",
            "raise ModuleNotFoundError(\"No module named 'blaxel.core.missing'\")",
        )
        assert _is_optional_dependency_error(type(exc), exc) is False

    def test_missing_dep_without_name_outside_integration_is_not_optional(self):
        exc = _raise_in_sdk(
            "core/models/__init__.py",
            "raise ModuleNotFoundError(\"No module named 'llama_index'\")",
        )
        assert _is_optional_dependency_error(type(exc), exc) is False

    def test_similar_application_path_does_not_count_as_optional_integration(self):
        exc = _raise_in_file(
            "/tmp/customer/blaxel/openai/model.py",
            "raise ModuleNotFoundError(\"No module named 'agents'\", name='agents')",
        )
        assert _is_optional_dependency_error(type(exc), exc) is False

    def test_missing_nested_blaxel_module_inside_integration_is_not_optional(self):
        exc = ModuleNotFoundError(
            "No module named 'blaxel.pydantic.custom.gemni'",
            name="blaxel.pydantic.custom.gemni",
        )
        assert _is_optional_dependency_error(ModuleNotFoundError, exc) is False

    def test_wrapped_integration_import_guard_error_is_optional(self):
        cause = ModuleNotFoundError(
            "No module named 'blaxel.openai.model'",
            name="blaxel.openai.model",
        )
        exc = ImportError(
            "The openai extra dependencies are required to use the OpenAI Agents integration. "
            "Install them with: pip install blaxel[openai]"
        )
        exc.__cause__ = cause

        assert _is_optional_dependency_error(type(exc), exc) is True

    def test_missing_third_party_dep_outside_integration_is_not_optional(self):
        exc = _raise_in_sdk(
            "core/common/settings.py",
            "raise ModuleNotFoundError(\"No module named 'httpx'\", name='httpx')",
        )
        assert _is_optional_dependency_error(type(exc), exc) is False

    def test_core_module_import_error_is_not_optional(self):
        exc = ModuleNotFoundError(
            "No module named 'blaxel.core.missing'", name="blaxel.core.missing"
        )
        assert _is_optional_dependency_error(type(exc), exc) is False

    def test_non_import_error_is_not_optional(self):
        exc = ValueError("not an import error")
        assert _is_optional_dependency_error(type(exc), exc) is False

    def test_circular_import_error_cause_is_not_optional(self):
        exc = ImportError("wrapped import failed")
        exc.__cause__ = exc

        assert _is_optional_dependency_error(type(exc), exc) is False


class TestMissingModuleName:
    """Cover recovering the missing module name used by import-error filtering."""

    def test_prefers_the_name_attribute(self):
        exc = ModuleNotFoundError("No module named 'llama_index'", name="llama_index")
        assert _missing_module_name(exc) == "llama_index"

    def test_falls_back_to_the_message_when_name_is_missing(self):
        exc = ModuleNotFoundError("No module named 'llama_index'")
        assert getattr(exc, "name", None) is None
        assert _missing_module_name(exc) == "llama_index"

    def test_parses_a_dotted_submodule_from_the_message(self):
        exc = ImportError("No module named 'llama_index.llms.openai'")
        assert _missing_module_name(exc) == "llama_index.llms.openai"

    def test_returns_empty_when_no_module_name_is_present(self):
        exc = ImportError("cannot import name 'Foo' from 'bar'")
        assert _missing_module_name(exc) == ""


@pytest.mark.parametrize(
    ("workspace", "user"),
    [
        ("acme-staging", {"id": "acme-staging"}),
        ("", None),
        ("/Users/customer/private project", None),
    ],
)
def test_event_user_is_the_workspace(monkeypatch, workspace, user):
    """The workspace name is the Sentry user, so issues count affected workspaces."""
    monkeypatch.setattr(type(sentry.settings), "workspace", property(lambda _self: workspace))
    exc = _raise_in_file(_sdk_filename("core/private_failure.py"), "raise RuntimeError('x')")

    event = sentry._error_to_sentry_event(exc, "excepthook")

    assert event.get("user") == user


class TestServerResponseErrorClassification:
    """Typed Blaxel API errors are server responses the caller must handle, not SDK bugs."""

    def test_unexpected_status_is_a_server_response(self):
        assert _is_server_response_error(errors.UnexpectedStatus(403, b"forbidden", {})) is True

    def test_conflict_and_rate_limit_are_server_responses(self):
        assert _is_server_response_error(errors.ConflictError(409, b"", {})) is True
        assert _is_server_response_error(errors.RateLimitError(429, b"", {})) is True

    def test_legacy_response_error_is_a_server_response(self):
        error = ResponseError(httpx.Response(403, content=b'{"error": "Forbidden"}'))
        assert _is_server_response_error(error) is True

    def test_base_blaxel_error_is_a_server_response(self):
        assert _is_server_response_error(BlaxelError("boom", status=403)) is True

    @pytest.mark.parametrize(
        "exc",
        [
            KeyError("metadata"),
            TypeError("bad type"),
            AttributeError("missing attr"),
            ValueError("bad value"),
            RuntimeError("generic"),
            httpx.ConnectError("connection refused"),
        ],
    )
    def test_genuine_sdk_and_transport_failures_are_not_server_responses(self, exc):
        assert _is_server_response_error(exc) is False
