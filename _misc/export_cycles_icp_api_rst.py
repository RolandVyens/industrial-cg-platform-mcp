# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Generate Sphinx RST API reference files for Cycles PropertyGroup types
that ``doc/python_api/sphinx_doc_gen.py`` does not emit by default
(e.g. ``CyclesRenderSettings``, ``CyclesViewLayerSettings``,
``CyclesWorldSettings``, ``CyclesObjectSettings``, ``CyclesLightSettings``).

Usage (run via Blender Industrial CG Platform):

    blender --background --factory-startup --python _misc/export_cycles_icp_api_rst.py -- <dst_api_dir>
"""

__all__ = (
    "main",
)

import os
import sys

_SKIP_PROPS = frozenset({"rna_type", "name"})


def _format_prop_type(prop: object) -> str:
    ptype = getattr(prop, "type", "")
    if ptype == "BOOLEAN":
        return "bool"
    if ptype == "INT":
        if getattr(prop, "is_array", False):
            return "array of int"
        return "int"
    if ptype == "FLOAT":
        if getattr(prop, "subtype", "") == "COLOR":
            return ":class:`mathutils.Color`"
        if getattr(prop, "is_array", False):
            return "array of float"
        return "float"
    if ptype == "STRING":
        return "str"
    if ptype == "ENUM":
        items = [it.identifier for it in getattr(prop, "enum_items", ())]
        if items:
            joined = ", ".join("'{}'".format(i) for i in items)
            return "enum in [{}]".format(joined)
        return "enum"
    if ptype == "POINTER":
        fixed = getattr(prop, "fixed_type", None)
        if fixed is not None:
            return ":class:`bpy.types.{}`".format(fixed.identifier)
        return "Pointer"
    if ptype == "COLLECTION":
        fixed = getattr(prop, "fixed_type", None)
        if fixed is not None:
            return ":class:`bpy_prop_collection` of :class:`bpy.types.{}`".format(fixed.identifier)
        return "Collection"
    return str(ptype).lower()


def _format_range_default(prop: object) -> str:
    parts: list[str] = []
    ptype = getattr(prop, "type", "")
    if ptype in {"INT", "FLOAT"}:
        hmin = getattr(prop, "hard_min", None)
        hmax = getattr(prop, "hard_max", None)
        if hmin is not None and hmax is not None:
            parts.append("in [{}, {}]".format(hmin, hmax))
    if hasattr(prop, "default"):
        default = getattr(prop, "default")
        if ptype == "FLOAT" and getattr(prop, "is_array", False):
            default = tuple(round(float(v), 4) for v in getattr(prop, "default_array", ()))
        elif ptype == "INT" and getattr(prop, "is_array", False):
            default = tuple(int(v) for v in getattr(prop, "default_array", ()))
        parts.append("default {!r}".format(default))
    if not parts:
        return ""
    return " (" + ", ".join(parts) + ")"


def _render_type_rst(type_name: str, rna_type: object) -> str:
    title = "{}(PropertyGroup)".format(type_name)
    lines = [
        title,
        "=" * len(title),
        "",
        ".. currentmodule:: bpy.types",
        "",
        "base classes --- :class:`bpy_struct`, :class:`PropertyGroup`",
        "",
        "",
        ".. class:: {}(PropertyGroup)".format(type_name),
        "",
    ]
    desc = (getattr(rna_type, "description", "") or "").strip()
    if desc:
        lines.append("   " + desc)
        lines.append("")

    props = sorted(
        (p for p in getattr(rna_type, "properties") if p.identifier not in _SKIP_PROPS),
        key=lambda p: p.identifier,
    )
    for prop in props:
        pdesc = (getattr(prop, "description", "") or getattr(prop, "name", "") or "").strip()
        pdesc = " ".join(pdesc.splitlines())
        suffix = _format_range_default(prop)
        lines.append("   .. attribute:: {}".format(prop.identifier))
        lines.append("")
        if pdesc or suffix:
            lines.append("      {}{}".format(pdesc, suffix))
            lines.append("")
        lines.append("      :type: {}".format(_format_prop_type(prop)))
        lines.append("")

    return "\n".join(lines) + "\n"


def _collect_cycles_rna_types() -> list[tuple[str, object]]:
    import bpy  # pylint: disable=import-error

    scene = bpy.context.scene
    vl = bpy.context.view_layer
    world = scene.world or bpy.data.worlds.new("_icp_doc_world")
    obj = scene.objects[0] if scene.objects else bpy.data.objects.new("_icp_doc_obj", None)
    light = bpy.data.lights.new("_icp_doc_light", "POINT")

    targets = (
        ("CyclesRenderSettings", getattr(scene, "cycles", None)),
        ("CyclesViewLayerSettings", getattr(vl, "cycles", None)),
        ("CyclesWorldSettings", getattr(world, "cycles", None)),
        ("CyclesObjectSettings", getattr(obj, "cycles", None)),
        ("CyclesLightSettings", getattr(light, "cycles", None)),
    )
    results: list[tuple[str, object]] = []
    for fallback_name, instance in targets:
        if instance is None or not hasattr(instance, "bl_rna"):
            continue
        rna_type = instance.bl_rna
        type_name = getattr(rna_type, "identifier", "") or fallback_name
        results.append((type_name, rna_type))
    return results


def main() -> int:
    argv = sys.argv
    if "--" not in argv or argv.index("--") + 1 >= len(argv):
        print("Usage: blender --background --python _misc/export_cycles_icp_api_rst.py -- <dst_api_dir>")
        return 1

    dst_dir = argv[argv.index("--") + 1]
    os.makedirs(dst_dir, exist_ok=True)

    written = 0
    for type_name, rna_type in _collect_cycles_rna_types():
        rst_text = _render_type_rst(type_name, rna_type)
        out_path = os.path.join(dst_dir, "bpy.types.{}.rst".format(type_name))
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(rst_text)
        written += 1
        print("Wrote {}".format(out_path))

    print("Exported {:d} Cycles PropertyGroup RST files.".format(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
