# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""
End-to-end live verification of ``icp-blender-mcp`` against real
Blender Industrial CG Platform binaries (interactive socket bridge + CLI mode).
"""

__all__ = (
    "main",
)

import argparse
import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

_REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _wait_for_port(host: str, port: int, timeout: float = 30.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return
        except OSError:
            time.sleep(0.25)
    raise TimeoutError("Timed out waiting for Blender MCP bridge on {:s}:{:d}".format(host, port))


def _parse_tool_json(call_result: object) -> dict[str, object]:
    content = getattr(call_result, "content", ())
    assert content, "Empty MCP tool response"
    text = getattr(content[0], "text", "")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as ex:
        raise AssertionError("Non-JSON MCP tool response: {!r}".format(text)) from ex
    assert isinstance(data, dict), "Expected JSON dict, got {!r}".format(type(data))
    return data


async def _verify_runtime(
    blender_exe: str,
    expected_version: list[int],
    port: int,
    work_dir: str,
) -> dict[str, object]:
    os.makedirs(work_dir, exist_ok=True)
    addon_parent = os.path.join(_REPO_DIR, "addon")
    bridge_script = os.path.join(work_dir, "start_bridge.py")
    test_blend = os.path.join(work_dir, "icp_cli_test.blend")

    with open(bridge_script, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(
            "import sys\n"
            "sys.path.insert(0, {!r})\n"
            "import bpy\n"
            "bpy.ops.wm.save_as_mainfile(filepath={!r})\n"
            "from blender_mcp_addon import execute_blocking, mcp_to_blender_server\n"
            "mcp_to_blender_server.start('127.0.0.1', {:d})\n"
            "print('ICP_BRIDGE_READY', flush=True)\n"
            "try:\n"
            "    execute_blocking.run()\n"
            "finally:\n"
            "    mcp_to_blender_server.stop()\n".format(addon_parent, test_blend, port)
        )

    proc = subprocess.Popen(
        [
            blender_exe,
            "--background",
            "--factory-startup",
            "--online-mode",
            "--python",
            bridge_script,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    try:
        _wait_for_port("127.0.0.1", port, timeout=30.0)

        env = os.environ.copy()
        env["PYTHONPATH"] = os.path.join(_REPO_DIR, "mcp")
        env["BLENDER_MCP_HOST"] = "127.0.0.1"
        env["BLENDER_MCP_PORT"] = str(port)
        env["BLENDER_PATH"] = blender_exe
        iso_dir = os.path.join(work_dir, "iso_user")
        os.makedirs(iso_dir, exist_ok=True)
        env["BLENDER_USER_RESOURCES"] = iso_dir

        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "blmcp"],
            env=env,
        )

        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                init = await session.initialize()
                assert init.serverInfo.name == "icp-blender-mcp", init.serverInfo

                # 1. Live environment info before edits.
                env_before = _parse_tool_json(
                    await session.call_tool("get_icp_environment_info", {})
                )
                assert env_before["status"] == "ok", env_before
                res_before = env_before["result"]
                assert isinstance(res_before, dict)
                assert res_before["blender_version"] == expected_version, res_before
                assert res_before["is_industrial_cg_platform"] is True, res_before
                caps = res_before["capabilities"]
                assert isinstance(caps, dict)
                for key in (
                    "deep_exr",
                    "exr_overscan",
                    "atmosphere_volume",
                    "light_motion_blur",
                    "shadow_color",
                    "lightgroup_lobe_passes",
                ):
                    assert caps[key] is True, (key, caps)

                # 2. Bundled ICP API docs lookup & search.
                atmo_doc = _parse_tool_json(
                    await session.call_tool(
                        "get_python_api_docs",
                        {"identifier": "bpy.types.ShaderNodeAtmosphereVolume"},
                    )
                )
                assert atmo_doc["found"] is True, atmo_doc
                assert "samples_per_light" in str(atmo_doc.get("content", "")), atmo_doc

                cycles_doc = _parse_tool_json(
                    await session.call_tool(
                        "get_python_api_docs",
                        {"identifier": "bpy.types.CyclesRenderSettings"},
                    )
                )
                assert cycles_doc["found"] is True, cycles_doc
                assert "deep_simple_mode" in str(cycles_doc.get("content", "")), cycles_doc
                assert "use_overscan" in str(cycles_doc.get("content", "")), cycles_doc

                lobe_search = _parse_tool_json(
                    await session.call_tool(
                        "search_api_docs",
                        {"query": "use_lightgroup_light_pass_aovs"},
                    )
                )
                assert lobe_search.get("hits"), lobe_search

                # 3. Live execute_blender_code mutating ICP features.
                exec_resp = _parse_tool_json(
                    await session.call_tool(
                        "execute_blender_code",
                        {
                            "code": (
                                "import bpy\n"
                                "scene = bpy.context.scene\n"
                                "vl = bpy.context.view_layer\n"
                                "scene.render.engine = 'CYCLES'\n"
                                "scene.cycles.use_overscan = True\n"
                                "scene.cycles.overscan_size = 10.0\n"
                                "scene.cycles.deep_simple_mode = True\n"
                                "vl.use_deep = True\n"
                                "vl.cycles.use_pass_atmosphere = True\n"
                                "world = scene.world\n"
                                "world.cycles.shadow_color = (0.1, 0.2, 0.3)\n"
                                "nt = world.node_tree\n"
                                "node = nt.nodes.new('ShaderNodeAtmosphereVolume')\n"
                                "node.attenuation = 0.25\n"
                                "node.samples_per_light = 16\n"
                                "result = {\n"
                                "    'attenuation': round(node.attenuation, 4),\n"
                                "    'samples_per_light': node.samples_per_light,\n"
                                "    'shadow_color': [round(c, 3) for c in world.cycles.shadow_color],\n"
                                "}\n"
                            ),
                        },
                    )
                )
                assert exec_resp["status"] == "ok", exec_resp
                assert exec_resp["result"]["samples_per_light"] == 16, exec_resp

                # 4. Live environment info after edits reflects mutations.
                env_after = _parse_tool_json(
                    await session.call_tool("get_icp_environment_info", {})
                )
                active_after = env_after["result"]["active_scene"]
                assert active_after["deep_exr"]["view_layer_use_deep"] is True, active_after
                assert active_after["deep_exr"]["deep_simple_mode"] is True, active_after
                assert active_after["exr_overscan"]["use_overscan"] is True, active_after
                assert active_after["atmosphere_volume"]["use_pass_atmosphere"] is True, active_after
                assert active_after["atmosphere_volume"]["world_has_atmosphere_node"] is True, active_after

                # 5. Background CLI mode via BLENDER_PATH.
                cli_info = _parse_tool_json(
                    await session.call_tool(
                        "get_icp_environment_info_for_cli",
                        {"blend_file": test_blend},
                    )
                )
                assert cli_info["status"] == "ok", cli_info
                assert cli_info["blender_version"] == expected_version, cli_info
                assert cli_info["is_industrial_cg_platform"] is True, cli_info
                assert cli_info["capabilities"]["light_motion_blur"] is True, cli_info
                assert cli_info["input_source"] in {"disk", "live_snapshot"}, cli_info
                if cli_info["input_source"] == "live_snapshot":
                    assert cli_info["active_scene"]["exr_overscan"]["use_overscan"] is True, cli_info
                assert not any(name.startswith("icp_cli_test_mcp_") for name in os.listdir(work_dir))

                return {
                    "server_name": init.serverInfo.name,
                    "server_version": init.serverInfo.version,
                    "blender_exe": blender_exe,
                    "expected_version": expected_version,
                    "live_env_before": res_before,
                    "live_env_after_active_scene": active_after,
                    "cli_env": cli_info,
                    "api_doc_checks": {
                        "ShaderNodeAtmosphereVolume": True,
                        "CyclesRenderSettings": True,
                        "search_use_lightgroup_light_pass_aovs_hits": len(lobe_search["hits"]),
                    },
                    "execute_icp_code_result": exec_resp["result"],
                    "passed": True,
                }
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


def main() -> int:
    parser = argparse.ArgumentParser(description="Live E2E verification for icp-blender-mcp.")
    parser.add_argument("--blender-52", required=True, help="Path to ICP 5.2.5 blender.exe")
    parser.add_argument("--blender-53", required=True, help="Path to ICP 5.3.1 blender.exe")
    parser.add_argument("--output-json", required=True, help="Path to write JSON verification receipt")
    args = parser.parse_args()

    out_dir = os.path.dirname(os.path.abspath(args.output_json))
    os.makedirs(out_dir, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="icp_mcp_e2e_") as tmp_dir:
        r52 = asyncio.run(
            _verify_runtime(
                args.blender_52,
                [5, 2, 5],
                19876,
                os.path.join(tmp_dir, "r52"),
            )
        )
        r53 = asyncio.run(
            _verify_runtime(
                args.blender_53,
                [5, 3, 1],
                19877,
                os.path.join(tmp_dir, "r53"),
            )
        )

    summary = {
        "status": "passed",
        "results": {
            "5.2.5": r52,
            "5.3.1": r53,
        },
    }
    with open(args.output_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=2)
    print("ICP LIVE E2E PASSED. Receipt:", args.output_json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
