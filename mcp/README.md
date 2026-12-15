# Industrial CG Platform Blender MCP (`icp-blender-mcp`)

## Description
A lightweight MCP (Model Context Protocol) server dedicated to **Blender Industrial CG Platform** (5.2.5 LTS / 5.3.1), derived from Blender Lab's official `blender_mcp` under GPL-3.0-or-later.

Allows LLM assistants to interact with a running Blender Industrial CG Platform instance - inspecting scenes, checking ICP capabilities (`get_icp_environment_info`), querying bundled ICP Python API docs, executing Python code, rendering, and navigating the interface.

## Setup

Industrial CG Platform 5.2.5 LTS and 5.3.1 include `icp-blender-mcp` **1.0.6**,
its dependencies and the bridge on Windows x64 and Linux x86_64 (Beta).
No separate Python or server installation is needed.

1. Open **MCP > Configure...** in Blender. The bridge add-on is disabled by
   default. Opening the window enables it without starting the bridge.
2. With **Allow Online Access** enabled, click **Start** to listen on `localhost:9877`.
3. Click **Add** or **Copy Config** for Claude Desktop, Cursor, local VS Code
   Copilot or Codex. Reload the client and review its trust prompts.

See the [MCP setup guide](../readme.md#mcp-server) for startup preferences,
connection checks and client configuration.

### Optional installation from source

Use a dedicated Python 3.10+ environment because the upstream server also uses
the `blmcp` module name. From the repository root, run

```sh
python -m pip install ./mcp
```

Give the client the absolute path to the environment's `icp-blender-mcp`
executable. Set `BLENDER_PATH` to the Industrial CG Platform executable for
`*_for_cli` tools. Use `get_icp_environment_info` to check the running Blender
instance.

## Examples

You can find more examples in the [documentation](https://www.blender.org/lab/mcp-server/).

### Example 1: Data-block renaming: fix types

**Demo file**: [Pebble Scattering](https://www.blender.org/download/demo/geometry-nodes/fields/pebble_scattering.blend)

**User prompt**: "With the current open Blender file fix the name of all the data-blocks to remove typos. Report back which data-blocks got fixed."

**Expected behaviour:**
- `GRP-rocks` → `GRP-pebble` [optionally, this is more opiniated]
- `LGT-Lights` → `LGT-lights`
- `Compositing Nodetree` → `Compositing Node Tree`

### Example 2: Querying data relations using natural language

**Demo file**: [Pebble Scattering](https://www.blender.org/download/demo/geometry-nodes/fields/pebble_scattering.blend)

**User prompt**: "Which objects are using the following material: pebbles"

**Expected behaviour:**
7 objects:
- `GEO-pebble`
- `GEO-pebble.001`
- `GEO-pebble.002`
- `GEO-pebble.003`
- `GEO-pebble.004`
- `GEO-pebble.005`
- `GEO-pebble.006`

### Example 3: Querying data relations using natural language

**Demo file**: [Classroom](https://download.blender.org/demo/test/classroom.zip)

**User prompt**: "Analyze the scene and list the outliers: objects with highest polygon count but smaller size from the camera point of view."

**Expected behavior:**
An analysis that consider the final amount of polygons after the object modifiers are applied. This usually happens by getting the object from the dependency graph.

The biggest outliers are: `coat 1` and `alphabet`.

Depending on whether or not the RENDER context was used (as oppose to the VIEWPORT context), the biggest outlier (`coat 1`) may show 37k or 74k polygons. This is the only object that has a modifier which is only used for rendering. Every other object should report the same poly-count regardless of the context.

## Privacy Policy
See our privacy policy: https://www.blender.org/privacy-policy/

## Support
For ICP issues: https://github.com/RolandVyens/industrial-cg-platform-mcp/issues
