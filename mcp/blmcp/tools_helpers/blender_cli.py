# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Run tool-code via ``blender --background``.
"""

__all__ = (
    "run_blender_cli",
    "synced_blend_for_cli",
)

import contextlib
import json
import logging
import os
import subprocess
import tempfile
from collections.abc import Generator

from blmcp.tools_helpers.connection import BlenderUnavailableError, send_code

_log = logging.getLogger(__name__)

_RESULT_PREFIX = "__BLMCP_RESULT__"
_ERROR_PREFIX = "__BLMCP_ERROR__"
_CLI_TIMEOUT = 120.0
_DIAGNOSTIC_LIMIT = 4096


def _diagnostics(stdout: str | bytes | None, stderr: str | bytes | None) -> str:
    def tail(value: str | bytes | None) -> str:
        if isinstance(value, bytes):
            value = value.decode("utf-8", errors="replace")
        return (value or "")[-_DIAGNOSTIC_LIMIT:]

    return "stdout (tail): {:s}\nstderr (tail): {:s}".format(tail(stdout), tail(stderr))


def _get_blender_path() -> str:
    return os.environ.get("BLENDER_PATH", "blender")


def run_blender_cli(
    blend_file: str,
    code: str,
    timeout: float = _CLI_TIMEOUT,
) -> dict[str, object]:
    """
    Run Python code inside ``blender --background``.

    *blend_file* is the path to the ``.blend`` file to open.
    *code* is executed via ``exec()`` and should assign to ``result``.

    Returns the JSON-de-serialized ``result`` value.
    """
    blender = _get_blender_path()

    wrapper = (
        "import json\n"
        "try:\n"
        "    _ns = {{'result': {{}}}}\n"
        "    exec({!r}, _ns)\n"
        "    _result = _ns['result']\n"
        "    if not isinstance(_result, dict):\n"
        "        raise TypeError(\n"
        "            'The `result` variable must be a dict, not ' +\n"
        "            type(_result).__name__ +\n"
        "            '. Wrap your return value: `result = {{\"key\": value}}`')\n"
        # This only executes arbitrary (LLM-generated) code, not regular tools,
        # so use `default=repr` (equivalent to `strict_json=False`).
        '    print("{:s}" + json.dumps(_result, default=repr))\n'
        "except Exception as ex:\n"
        '    print("{:s}" + json.dumps(str(ex)))\n'
    ).format(code, _RESULT_PREFIX, _ERROR_PREFIX)

    try:
        proc = subprocess.run(
            [blender, "--background", blend_file, "--python-expr", wrapper],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as ex:
        raise RuntimeError("Blender CLI timed out after {:.0f}s\n{:s}".format(
            timeout, _diagnostics(ex.stdout, ex.stderr),
        )) from ex
    except FileNotFoundError as ex:
        raise RuntimeError(
            "Blender executable not found at '{:s}'. "
            "Set the BLENDER_PATH environment variable to your Blender Industrial CG Platform executable.".format(
                blender,
            )
        ) from ex

    if proc.returncode != 0:
        raise RuntimeError("Blender CLI exited with code {:d}\n{:s}".format(
            proc.returncode, _diagnostics(proc.stdout, proc.stderr),
        ))

    for line in proc.stdout.splitlines():
        if line.startswith(_RESULT_PREFIX):
            result = json.loads(line[len(_RESULT_PREFIX):])
            if not isinstance(result, dict):
                raise TypeError("Expected dict from Blender CLI, got {!r}".format(type(result)))
            return result
        if line.startswith(_ERROR_PREFIX):
            message = str(json.loads(line[len(_ERROR_PREFIX):]))[-_DIAGNOSTIC_LIMIT:]
            raise RuntimeError("Blender error: {:s}".format(message))

    raise RuntimeError(
        "No result marker in Blender output.\n{:s}".format(_diagnostics(proc.stdout, proc.stderr))
    )


@contextlib.contextmanager
def synced_blend_for_cli(blend_file: str) -> Generator[str, None, None]:
    """
    Context manager that ensures *blend_file* reflects unsaved changes.

    When a running Blender instance has the same file open with unsaved
    modifications, a unique copy is saved beside the original and yielded. The copy is
    deleted on exit. When the bridge explicitly refuses connection or the file is clean,
    *blend_file* is yielded unchanged.
    """
    temp_path: str | None = None
    reservation: str | None = None
    try:
        try:
            response = send_code(
                "import bpy, os\n"
                "result = {\"is_dirty\": bpy.data.is_dirty, \"filepath\": bpy.data.filepath}\n",
                strict_json=True,
            )
        except BlenderUnavailableError:
            # No running Blender instance, use the on-disk file as-is.
            yield blend_file
            return

        if response.get("status") != "ok":
            raise RuntimeError(str(response.get("message", "Unknown error")))
        result = response["result"]
        if (not isinstance(result, dict)
                or not isinstance(result.get("is_dirty"), bool)
                or not isinstance(result.get("filepath"), str)):
            raise RuntimeError("Invalid scene state response from Blender")
        is_dirty = result["is_dirty"]
        blender_filepath = result["filepath"]

        # Compare normalized paths to see if this is the same file.
        if (
            not blender_filepath
            or os.path.normcase(os.path.realpath(blend_file)) != os.path.normcase(os.path.realpath(blender_filepath))
        ):
            yield blend_file
            return

        if not is_dirty:
            yield blend_file
            return

        # Reserve a random name using an exclusive directory, but save its
        # sibling .blend so relative paths retain the original directory.
        reservation = tempfile.mkdtemp(
            prefix=os.path.splitext(os.path.basename(blend_file))[0] + "_mcp_",
            dir=os.path.dirname(os.path.abspath(blend_file)),
        )
        candidate = reservation + ".blend"
        if os.path.lexists(candidate):
            raise RuntimeError("Scene snapshot path already exists")
        temp_path = candidate
        save_response = send_code(
            "import bpy, os\n"
            "if os.path.lexists({!r}):\n"
            "    result = {{'saved': False, 'conflict': True}}\n"
            "elif bpy.data.filepath != {!r}:\n"
            "    raise RuntimeError('Active Blender file changed before snapshot')\n"
            "elif not os.path.isdir({!r}):\n"
            "    raise RuntimeError('Scene snapshot reservation expired')\n"
            "else:\n"
            "    _saved = bpy.ops.wm.save_as_mainfile(filepath={!r}, copy=True)\n"
            "    result = {{'saved': 'FINISHED' in _saved}}\n".format(
                temp_path, blender_filepath, reservation, temp_path,
            ),
            strict_json=True,
        )
        saved = save_response.get("result")
        if isinstance(saved, dict) and saved.get("conflict") is True:
            # The save did not touch this conflicting file, so neither may we.
            temp_path = None
            raise RuntimeError("Scene snapshot path already exists")
        if save_response.get("status") != "ok":
            raise RuntimeError(str(save_response.get("message", "Unknown error")))
        if (not isinstance(saved, dict) or saved.get("saved") is not True
                or not os.path.isfile(temp_path) or os.path.getsize(temp_path) == 0):
            raise RuntimeError("Blender did not finish saving the scene snapshot")
        yield temp_path
    finally:
        if temp_path is not None:
            try:
                os.remove(temp_path)
            except FileNotFoundError:
                pass
            except OSError as ex:
                _log.warning("Failed to remove temporary file '{:s}': {:s}".format(temp_path, str(ex)))
        if reservation is not None:
            try:
                # Never recursively remove unexpected files.
                os.rmdir(reservation)
            except OSError as ex:
                _log.warning("Failed to remove snapshot reservation '%s': %s", reservation, ex)
