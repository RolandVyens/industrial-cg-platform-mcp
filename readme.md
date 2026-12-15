# Industrial CG Platform Blender MCP (`icp-blender-mcp`)

Connect an MCP client to **Industrial CG Platform** to inspect scenes, query the
bundled Python API reference, run Blender scripts and render. This project is
derived from Blender Lab's [blender_mcp](https://projects.blender.org/lab/blender_mcp)
and licensed under [GPL-3.0-or-later](LICENSE).

## MCP Server

Industrial CG Platform [5.3.1](https://github.com/RolandVyens/industrial-cg-platform/releases/tag/industrial-cg-platform-5.3.1-r4)
and [5.2.5 LTS](https://github.com/RolandVyens/industrial-cg-platform/releases/tag/industrial-cg-platform-5.2.5-r4)
include **`icp-blender-mcp` 1.0.6**, its dependencies and the Blender bridge in
both the Windows x64 ZIP and Linux x86_64 Beta archive. No separate server,
Python or pip installation is needed.

1. In Blender, open **MCP > Configure...** from the top bar. The menu is always
   available. The bridge add-on is disabled by default. Opening the window for
   the first time enables the add-on without opening a listening socket.
2. With **Allow Online Access** enabled in Blender, click **Start** in the window
   or choose **MCP > Start Bridge**. The default address is `localhost:9877`.
3. Click **Add** for Claude Desktop, Cursor, local VS Code Copilot or Codex.
   Use **Copy Config** for manual setup. Reload the client and review its trust
   prompts.
4. Use **Check Connection** to test the bundled server and Blender bridge.
   To check the connection from your client, ask it to run
   `get_icp_environment_info` and report the active Blender build.

### Blender Add-on

**Auto Start** is on by default. Once you save preferences with the add-on
enabled, the bridge starts on subsequent GUI launches if Blender allows online
access. Turn off **Auto Start** for manual startup. Background mode ignores
this setting. Closing the configuration window leaves a running bridge active.
Use **Stop** to stop it.

The window and **Edit > Preferences > Add-ons > MCP (Industrial CG Platform)**
share the host, port, startup delay, polling and logging settings. Stop the
bridge before changing its address. Use different ports for multiple bridges.

### Client configuration

Use **Update** after moving the Blender folder to refresh the client's absolute
paths. Setup preserves other MCP entries, backs up changed files and asks
before replacing a conflicting ICP entry. Use **Copy Config** to edit unsupported
or commented JSON manually. Codex TOML comments and tool policies are retained.
Closing the window during setup cancels the worker. Check the client settings
afterward, since an update may already have been saved.

Cursor opens its own installation prompt. VS Code setup targets the current
local Copilot user configuration. Configure remote, WSL and container sessions
separately. On Linux, Claude Desktop settings use `~/.config/Claude` or the
`Claude` directory under `XDG_CONFIG_HOME`.

### Optional installation from source

The MCP client launches `icp-blender-mcp` as a separate process over stdio.
For interactive tools, the server sends requests over TCP to the Blender
add-on in [`addon/blender_mcp_addon/`](addon/blender_mcp_addon/).

For a custom setup, install from this checkout in a dedicated Python 3.10+
environment. The upstream server also uses the module name `blmcp`. On Windows,
run these commands in PowerShell from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\mcp
```

Give the client a distinct entry and replace both paths with your local paths.

```json
{
  "mcpServers": {
    "icp-blender-mcp": {
      "command": "C:/path/to/industrial-cg-platform-mcp/.venv/Scripts/icp-blender-mcp.exe",
      "env": {
        "BLENDER_PATH": "C:/path/to/industrial-cg-platform/blender.exe"
      }
    }
  }
}
```

Set `BLENDER_PATH` to the ICP executable for background `*_for_cli` tools.
These tools can launch Blender without a running bridge. If you change the
bridge address, set `BLENDER_MCP_HOST` and `BLENDER_MCP_PORT` to match.

Check that `initialize` returns the name `icp-blender-mcp` and version `1.0.6`.
The tool list includes `get_icp_environment_info` and
`get_icp_environment_info_for_cli`. Only the interactive bridge supports
deferred responses.

For background tools, a refused bridge connection allows reading the named
file from disk. A matching open file with unsaved edits uses a temporary copy
beside the original. A timeout, malformed response or failed save stops the
request. Check `get_icp_environment_info_for_cli.input_source` for `disk` or
`live_snapshot`. Synchronization depends on Blender's `bpy.data.is_dirty`.
Background Python edits can leave that flag unset. Use the connected tools to
inspect such changes directly or explicitly save a copy before opening it via CLI.
Synchronous CLI runs have a 120-second limit. A nonzero Blender exit
is a failure even if the script already printed a result.

## Tools and API reference

See [readme_tools.rst](readme_tools.rst) for the available tools and
[readme_local_llm.rst](readme_local_llm.rst) for a local llama.cpp setup.

The reference covers Deep EXR, EXR Overscan, Atmosphere Volume, Light Motion
Blur, Shadow Color and Lightgroup Lobe Passes. The offline `search_api_docs`
tool accepts complete feature names in English and Chinese, including
`Light Motion Blur` or `灯光运动模糊`, `Lightgroup Lobe Passes`
or `灯光组分项`, and `World Environment Fog` or `环境雾`. Searches for RNA names
still use the original full-text query.

- [`mcp/blmcp/data/`](mcp/blmcp/data/) contains ICP instructions in `prompts.yml`,
  the Python API reference in `api/` and manual excerpts in `manual/`.
- [`mcp/blmcp/tools/`](mcp/blmcp/tools/) contains the tools discovered at startup.
  Modules ending in `_toolcode` run inside Blender and are skipped during discovery.
- [`mcp/blmcp/tools_helpers/`](mcp/blmcp/tools_helpers/) contains shared utilities.
