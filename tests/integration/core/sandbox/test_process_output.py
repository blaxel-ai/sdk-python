"""Process output past the 64 KB a process response inlines, and streamed file reads."""

import pytest
import pytest_asyncio

from blaxel.core.sandbox import SandboxInstance
from tests.helpers import default_image, default_labels, unique_name

# 300,000 bytes on stdout: well past the 64 KB a process response inlines.
LINES = 3000
COMMAND = f"i=0; while [ $i -lt {LINES} ]; do printf '%099d\\n' $i; i=$((i+1)); done"
EXPECTED = "".join(f"{i:099d}\n" for i in range(LINES))
# What an older sandbox puts before the inlined tail of a cut output.
TRUNCATED = "[... truncated, see the process log file for the full output ...]\n"


@pytest.mark.asyncio(loop_scope="class")
class TestProcessOutput:
    sandbox: SandboxInstance
    # False on a sandbox image older than GET /process/{id}/logs/raw: the SDK
    # then falls back to the last 64 KB the process response inlines.
    serves_ranges: bool

    @pytest_asyncio.fixture(autouse=True, scope="class", loop_scope="class")
    async def setup_sandbox(self, request):
        request.cls.sandbox = await SandboxInstance.create(
            {
                "name": unique_name("process-output"),
                "image": default_image,
                "memory": 2048,
                "labels": default_labels,
            }
        )
        probe = await request.cls.sandbox.process.exec(
            {"command": "echo probe", "wait_for_completion": True}
        )
        try:
            await request.cls.sandbox.process.read_output(probe.pid)
            request.cls.serves_ranges = True
        except Exception as error:
            if "needs a newer sandbox API" not in str(error):
                raise
            request.cls.serves_ranges = False
        yield
        try:
            await self.sandbox.delete()
        except Exception:
            pass

    async def test_wait_returns_the_whole_stdout(self):
        started = await self.sandbox.process.exec({"command": COMMAND})
        done = await self.sandbox.process.wait(started.pid)
        if not self.serves_ranges:
            # Older image: wait() keeps the inlined tail, behind the
            # sandbox's truncation marker, instead of failing.
            assert done.stdout.startswith(TRUNCATED)
            tail = done.stdout[len(TRUNCATED) :]
            assert 0 < len(tail) < len(EXPECTED)
            assert EXPECTED.endswith(tail)
            return
        assert len(done.stdout) == len(EXPECTED)
        assert done.stdout == EXPECTED

    async def test_exec_wait_for_completion_returns_the_whole_stdout(self):
        result = await self.sandbox.process.exec({"command": COMMAND, "wait_for_completion": True})
        assert result.stdout == EXPECTED

    async def test_read_output_in_pieces(self):
        if not self.serves_ranges:
            pytest.skip("this sandbox image predates GET /process/{id}/logs/raw")
        result = await self.sandbox.process.exec({"command": COMMAND, "wait_for_completion": True})
        chunks = []
        offset = 0
        while True:
            part = await self.sandbox.process.read_output(
                result.pid, offset=offset, limit=64 * 1024
            )
            assert part.offset == offset
            chunks.append(part.data)
            offset = part.offset + len(part.data)
            if part.status != "running" and offset >= part.size:
                break
        assert b"".join(chunks).decode() == EXPECTED

    async def test_read_stream_reads_a_file_and_a_range(self):
        await self.sandbox.process.exec(
            {"command": f"{COMMAND} > /tmp/output.txt", "wait_for_completion": True}
        )
        whole = b"".join([chunk async for chunk in self.sandbox.fs.read_stream("/tmp/output.txt")])
        assert whole.decode() == EXPECTED
        part = b"".join(
            [
                chunk
                async for chunk in self.sandbox.fs.read_stream(
                    "/tmp/output.txt", offset=100, length=100
                )
            ]
        )
        assert part.decode() == EXPECTED[100:200]
