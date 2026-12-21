import os
from unittest.mock import Mock, patch

from openhands.runtime.impl.cli.cli_runtime import CLIRuntime


def test_output_is_drained_when_command_exits_before_first_poll(tmp_path):
    runtime = Mock(spec=CLIRuntime)
    runtime._workspace_path = str(tmp_path)
    streamed: list[str] = []
    runtime._shell_stream_callback = streamed.append
    read_fd, write_fd = os.pipe()
    with os.fdopen(write_fd, 'w') as writer:
        writer.write('first\nlast')
    process = Mock(returncode=0, stdout=os.fdopen(read_fd))
    process.poll.return_value = 0

    with (
        process.stdout,
        patch(
            'openhands.runtime.impl.cli.cli_runtime.subprocess.Popen',
            return_value=process,
        ),
    ):
        result = CLIRuntime._execute_shell_command(runtime, 'example', timeout=1)

    assert result.exit_code == 0
    assert result.content == 'first\nlast'
    assert streamed == ['first\n', 'last']
