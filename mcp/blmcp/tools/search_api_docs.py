# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

# pylint: disable=C0114  # See tool doc-string.

__all__ = (
    "register",
)

from blmcp.tools_helpers.rst_doc_search import (
    SEARCH_TOOL_DESCRIPTION,
    search,
    with_doc,
)
from mcp.server.fastmcp import FastMCP  # pylint: disable=import-error,no-name-in-module
from mcp.types import ToolAnnotations  # pylint: disable=import-error,no-name-in-module

# Only expand complete feature names. Leave identifier searches, longer queries
# and the manual corpus alone. Keep the RNA type in ambiguous property queries.
_ICP_FEATURES = {
    "light motion blur": "CyclesObjectSettings use_motion_blur",
    "\u706f\u5149\u8fd0\u52a8\u6a21\u7cca": "CyclesObjectSettings use_motion_blur",
    "\u5149\u6e90\u8fd0\u52a8\u6a21\u7cca": "CyclesObjectSettings use_motion_blur",
    "lightgroup lobe passes": "use_lightgroup_light_pass_aovs",
    "\u706f\u5149\u7ec4\u5206\u9879": "use_lightgroup_light_pass_aovs",
    "\u706f\u5149\u7ec4\u5206\u5c42": "use_lightgroup_light_pass_aovs",
    "deep exr": "ViewLayer use_deep",
    "\u6df1\u5ea6 exr": "ViewLayer use_deep",
    "exr overscan": "CyclesRenderSettings use_overscan",
    "\u8d85\u626b": "CyclesRenderSettings use_overscan",
    "atmosphere volume": "ShaderNodeAtmosphereVolume",
    "world environment fog": "ShaderNodeAtmosphereVolume",
    "\u73af\u5883\u96fe": "ShaderNodeAtmosphereVolume",
    "\u5927\u6c14\u4f53\u79ef": "ShaderNodeAtmosphereVolume",
    "shadow color": "shadow_color",
    "\u9634\u5f71\u989c\u8272": "shadow_color",
}


def register(mcp: FastMCP) -> None:
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Search API Docs",
            readOnlyHint=True,
        )
    )
    @with_doc(SEARCH_TOOL_DESCRIPTION.format(scope_name="Python API reference"))
    def search_api_docs(
        query: str,
        max_results: int = 20,
        context: int = 0,
        index: int | None = None,
    ) -> dict[str, object]:
        """
        Full-text search over the bundled Blender Python API reference.
        """
        return search(
            query=_ICP_FEATURES.get(" ".join(query.casefold().split()), query),
            scope="api",
            max_results=max_results,
            context=context,
            index=index,
        )
