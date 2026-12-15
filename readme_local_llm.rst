#########
Local LLM
#########

Prerequisites
=============

- This repository.
- `LLAMA.cpp <https://github.com/ggml-org/llama.cpp>`__ (version 8218 or newer).
- Industrial CG Platform 5.2.5 LTS or 5.3.1 with the bundled bridge.


Components
==========

Before going into details, here are the components which will need to run
with a brief explanation of what they do.

``llama.cpp`` (external project)
   Runs the LLM model.

``chat_client``: ``./chat_client/chat_client.py``
   A simple text mode chat client that connects ``llama.cpp`` to ``icp-blender-mcp``.

``icp-blender-mcp``: ``./mcp/``
   The MCP server that provides tools and connects the ``chat_client`` to ``blender_mcp_addon``.

``blender_mcp_addon``: ``./addon/``
   The Blender MCP add-on which connects Blender to the ``icp-blender-mcp`` server.

``blender``: (external project)
   An instance of Blender running ``blender_mcp_addon``,
   this can run in background or with a GUI.

   For the purpose of this document, we assume a graphical session.


Setup
=====

This example runs the ICP server from a source checkout with Python 3.10+ in a POSIX shell.
The built-in Blender client setup needs no separate Python installation.

Create & Activate a Virtual Environment:
   .. code-block::

      python3 -m venv .venv
      . .venv/bin/activate

Install Requirements & Blender MCP:
   .. code-block::

      python -m pip install -e ./mcp

   Check the installed command with ``icp-blender-mcp --help``.

Start the bundled bridge:
   Open Industrial CG Platform and enable **Allow Online Access**.
   Choose **MCP > Start Bridge**. Leave Blender running while using either
   client below. The default bridge address is ``localhost:9877``.

Download a Model via LLAMA.cpp:
   .. code-block::

      # This will download AND run the model, running afterwards will use the cache.

      # These are just examples.
      export HF_REPO="HeYujie/Qwen3.5-35B-A3B-abliterated-GGUF"
      export HF_FILE="Qwen3.5-35B-A3B-abliterated-Q8_0.gguf"

      llama-server --jinja --hf-repo $HF_REPO --hf-file $HF_FILE

   You can visit ``http://127.0.0.1:8080/`` to check this is working.


Usage
=====

There are two ways you can interact with the chat:
text mode client & the LLAMA.CPP web UI.

The web UI currently gives a much nicer experience with feedback while it's processing.
The text client is mainly useful for tests.


Text Mode Client
----------------

Ensure the ``llama-server`` is running:
   .. code-block::

      llama-server --jinja --hf-repo $HF_REPO --hf-file $HF_FILE

Run the chat client:
   Activate the virtual-environment (if you haven't already).

   .. code-block::

      python chat_client/chat_client.py --server-command icp-blender-mcp openai --api-url http://localhost:8080

   This starts ``icp-blender-mcp`` over stdio.


LLAMA.CPP Web UI
----------------

Ensure the ``llama-server`` is running:
   .. code-block::

      llama-server --jinja --hf-repo $HF_REPO --hf-file $HF_FILE

Run ``icp-blender-mcp`` with HTTP enabled:
   Activate the virtual-environment (if you haven't already).

   .. code-block::

      icp-blender-mcp --transport http --port 9191

Connect LLAMA.CPP to ``icp-blender-mcp``:
   - Open ``http://127.0.0.1:8080/`` in a web browser - you should see a chat prompt.
   - Click on the "Cog" icon at the top right.
   - Click on the "MCP" section in the settings.
   - Click on the "Add New Server" button.
   - Enter ``http://127.0.0.1:9191/`` for the "Server URL".
   - Click on "Update", you should see server instructions, tools ... etc.
   - Enable the MCP server (a switch at the top right).

     NOTE: for each new chat, you will need to enable ``icp-blender-mcp`` from the web UI.
