# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
#
# SPDX-License-Identifier: GPL-3.0-or-later

# pylint: disable=C0114  # See tool doc-string.

__all__ = (
    "register",
)

from blmcp.tools_helpers import (
    toolcode_format_call,
    toolcode_load_from_filepath,
    toolcode_wrap_with_calling_convention,
)
from blmcp.tools_helpers.blender_cli import run_blender_cli, synced_blend_for_cli
from blmcp.tools_helpers.connection import send_code
from mcp.server.fastmcp import FastMCP  # pylint: disable=import-error,no-name-in-module
from mcp.types import ToolAnnotations  # pylint: disable=import-error,no-name-in-module

_TOOL_CALL = toolcode_wrap_with_calling_convention(toolcode_load_from_filepath(__file__))


def register(mcp: FastMCP) -> None:
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Get Industrial CG Platform Environment Info",
            readOnlyHint=True,
        )
    )
    def get_icp_environment_info() -> dict[str, object]:
        """
        Inspect the connected Blender Industrial CG Platform runtime, available
        ICP capabilities (Deep EXR, EXR Overscan, Atmosphere Volume, Light Motion
        Blur, Shadow Color, Lightgroup Lobe Passes, bQt), and active scene settings.
        """
        return send_code(toolcode_format_call(_TOOL_CALL, None), strict_json=True)

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Get Industrial CG Platform Environment Info for Command-Line",
            readOnlyHint=True,
        )
    )
    def get_icp_environment_info_for_cli(blend_file: str) -> dict[str, object]:
        """
        Inspect ICP capabilities and active scene ICP settings by opening
        *blend_file* in background Blender (using ``BLENDER_PATH``).
        """
        with synced_blend_for_cli(blend_file) as synced_path:
            info = run_blender_cli(synced_path, toolcode_format_call(_TOOL_CALL, None))
            info["input_source"] = "disk" if synced_path == blend_file else "live_snapshot"
            return info
