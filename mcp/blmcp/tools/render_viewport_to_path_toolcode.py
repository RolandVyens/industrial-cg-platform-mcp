# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tool-code for rendering the current scene.
"""

__all__ = (
    "Params",
    "Result",
    "main",
)

from collections.abc import Callable
from typing import NamedTuple


class Params(NamedTuple):
    output_path: str


class Result(NamedTuple):
    status: str
    filepath: str | None = None
    message: str | None = None


# @include_begin: _template_render_to_file.py
def _render_to_file(filename, overrides):
    return {}
# @include_end


def main(params: Params) -> Result | Callable[[], dict[str, object] | None]:
    return _render_to_file(params.output_path, [])
