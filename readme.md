# Industrial CG Platform Blender MCP (`icp-blender-mcp`)

## Overview

A lightweight MCP (Model Context Protocol) server dedicated to **Blender Industrial CG Platform** (5.2.5 LTS / 5.3.1), derived from the official Blender Lab [blender_mcp](https://projects.blender.org/lab/blender_mcp) project under GPL-3.0-or-later.

It bundles the full Industrial CG Platform Python API reference (including Deep EXR, EXR Overscan, Atmosphere Volume / World Environment Fog, Light Motion Blur, Shadow Color, and Lightgroup Lobe Passes), ICP-specific LLM instructions (`prompts.yml`), and the `get_icp_environment_info` diagnostic tool.

----

The project is deliberately small, maintainable, and does no more than
necessary. It has two components that communicate over a TCP socket:

- A **Blender add-on** (`addon/blender_mcp_addon/`) that runs inside Blender Industrial CG Platform and executes requests (bundled with ICP 5.2.5 / 5.3.1 releases).
- An **MCP server** (`icp-blender-mcp`) that runs as a separate process, launched by the MCP client.

The data flow is:
```
MCP Client  <= MCP/stdio =>  icp-blender-mcp  <= TCP socket =>  Blender ICP Add-on
```


## Blender Add-on

Located in ``addon/blender_mcp_addon/``.

A Blender extension that allows the MCP server to communicate with a
running Blender instance. Enable **MCP (Industrial CG Platform)** in
**Edit > Preferences > Add-ons**. The bridge is included in the Windows
5.2.5 LTS and 5.3.1 packages and is disabled by default.

Allow **Online Access** in Blender's System preferences to start the bridge.
After enabling the extension, its **Auto Start** preference controls startup;
otherwise use **Start MCP Bridge Server**. Offline Blender startup remains
available and does not start a listener. Background `*_for_cli` tools use
`BLENDER_PATH` and do not require the interactive bridge.

The add-on provides a preferences panel for configuring the host, port,
and an optional auto-start setting.

### Functionality Overview

Note that this is intended to be a fairly minimal add-on.

Connectivity
   - Auto-start (optional), is non-blocking any issues can be viewed from the preferences.
   - Configurable polling intervals (active and idle rates) from preferences to avoid excessive overhead.
   - Client timeout protection - stalled connections are evicted.
   - Start/stop operators accessible from the preferences panel.
   - Deferred responses are supported only by the interactive add-on server;
     background mode requires requests to complete synchronously and rejects deferred results.




## MCP Server

### Bundled ICP releases

New integrated Windows and Linux x86_64 packages include the complete Server and platform-specific pinned dependencies.
Use the top **MCP** menu to start the bridge and open **Configure...**. The Qt window
uses the same runtime and style as ViewLayer Manager. **Add to AI** supports Claude
Desktop, Cursor, local VS Code Copilot, and Codex; **Copy Config** supports manual setup.
No separate Python or pip installation is needed for these complete packages.

Linux packages use their bundled `5.x/python/bin/python3.13` and the existing
Qt 6.9.3/X11 runtime. The Server wheel is shared across platforms; native
dependency wheels and executable paths are selected for each package. On Linux,
Claude Desktop configuration follows `~/.config/Claude` (or `XDG_CONFIG_HOME`),
while Cursor, local VS Code Copilot and Codex retain their standard home paths.

Opening Configure enables the bundled extension but cancels its pending startup
for this session. If Auto Start stays enabled, the bridge can start on the next
Blender launch; turn it off to keep startup manual. Online Access remains required.
Closing the configuration window keeps an already running bridge active. Closing
during client setup cancels that worker; check configuration status afterward,
because a complete update may already have been saved. Backups remain local.

Client setup preserves other MCP entries and backs up changed configuration files.
Updates to a conflicting ICP entry require confirmation. Unknown/commented JSON
formats are left intact; use Copy Config to edit them manually. Codex TOML comments
and existing tool policies are retained. Cursor uses its native installation prompt.
VS Code setup targets the current local Copilot user configuration, not the legacy
editor-managed format or a remote/WSL/container session.

Configured does not mean connected: reload your AI client and complete its trust
prompts. **Check Connection** checks the bundled Server and the current Blender
bridge, not the AI application's active session. Moving the Blender folder requires
**Update** to refresh the absolute paths stored by clients. Closing the Qt window
leaves the bridge running; use **Stop** to stop it. Online Access remains Blender's
native permission, and opening configuration does not silently enable it.

The standalone installation below remains available for other setups.

Located in ``mcp/blmcp/``, installed as a Python package with the
entry point ``icp-blender-mcp``.

An MCP client launches this process and communicates with it over
stdio. The server connects to the add-on's TCP socket to relay
requests to Blender.

Install from a local checkout in a dedicated environment. The upstream module
is also named `blmcp`, so sharing its interpreter can load the wrong server.
For example, from the repository root on Windows run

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

Set `BLENDER_PATH` to the actual ICP executable for background tools. The
interactive bridge defaults to `localhost:9877`; use `BLENDER_MCP_HOST` and
`BLENDER_MCP_PORT` if you change the extension's Host or Port preferences.
`get_icp_environment_info` checks the connected runtime and its ICP APIs.

Check that `initialize` returns the name `icp-blender-mcp` and the installed
project version. The tool list includes `get_icp_environment_info` and
`get_icp_environment_info_for_cli`. The client entry name can vary.
Use separate bridge ports when running multiple Blender integrations.

For background tools, a refused bridge connection allows reading the named
file from disk. A matching open file with unsaved edits uses a temporary copy
beside the original. A timeout, malformed response or failed save stops the
request. Check `get_icp_environment_info_for_cli.input_source` for `disk` or
`live_snapshot`. Synchronization depends on Blender's `bpy.data.is_dirty`.
Background Python edits can leave that flag unset. Use the connected tools to
inspect such changes directly or explicitly save a copy before opening it via CLI.
Synchronous CLI runs have a 120-second limit. A nonzero Blender exit
is a failure even if the script already printed a result.

See the [DB11 review and validation plan](DB11_MCP_PLAN.zh-CN.md) for scope
and test coverage.

The offline `search_api_docs` tool accepts complete feature names in English
and Chinese, including `Light Motion Blur` or `灯光运动模糊`, `Lightgroup Lobe Passes`
or `灯光组分项`, and `World Environment Fog` or `环境雾`. Searches for RNA names
still use the original full-text query.

``mcp/blmcp/data/``
   Data files bundled with the package.

   - ``prompts.yml`` provides instructions sent to the LLM at
     connection time.
   - ``api/`` contains Blender Python API reference in RST format.
   - ``manual/`` contains Blender user manual excerpts in RST format.

``mcp/blmcp/tools/``
   Each tool is a single module, auto-discovered at startup.
   Modules ending in ``_toolcode`` contain code that runs inside
   Blender (sent to the add-on for execution) and are skipped during
   discovery.

``mcp/blmcp/tools_helpers/``
   Shared utilities used by tools. Tools should not import from each
   other; shared logic lives here instead.


### Tools

See [readme_tools.rst](readme_tools.rst) for the tools the MCP server exposes.
