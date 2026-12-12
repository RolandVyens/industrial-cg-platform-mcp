# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tool-code for inspecting Blender Industrial CG Platform capabilities and scene settings.
"""

__all__ = (
    "Result",
    "main",
)

from typing import NamedTuple


class Result(NamedTuple):
    status: str
    blender_version: list[int]
    version_string: str
    build_branch: str
    build_hash: str
    is_industrial_cg_platform: bool
    capabilities: dict[str, bool]
    active_scene: dict[str, object]


def _decode_bytes(val: object) -> str:
    if isinstance(val, bytes):
        return val.decode("utf-8", errors="replace")
    return str(val)


def main(params: None) -> Result:
    del params
    import importlib.util
    from types import SimpleNamespace

    import bpy  # pylint: disable=import-error,no-name-in-module

    scene = bpy.context.scene
    vl = bpy.context.view_layer
    cycles = getattr(scene, "cycles", None)
    vl_cycles = getattr(vl, "cycles", None)
    img_settings = scene.render.image_settings
    world = scene.world
    world_cycles = getattr(world, "cycles", None) if world is not None else None

    has_deep_exr = (
        cycles is not None
        and hasattr(cycles, "deep_simple_mode")
        and hasattr(vl, "use_deep")
    )
    has_exr_overscan = cycles is not None and hasattr(cycles, "use_overscan")
    has_atmosphere_volume = hasattr(bpy.types, "ShaderNodeAtmosphereVolume")
    has_lightgroup_lobe = (
        vl_cycles is not None
        and hasattr(vl_cycles, "use_lightgroup_light_pass_aovs")
    )
    has_shadow_color = (
        "shadow_color" in bpy.types.PointLight.bl_rna.properties
        or (world_cycles is not None and hasattr(world_cycles, "shadow_color"))
    )
    has_light_motion_blur = False
    try:
        from cycles import ui as cycles_ui  # pylint: disable=import-error

        # Object motion settings also exist in upstream Blender. Probe the actual
        # light-panel entry without creating an object or changing the scene.
        context = SimpleNamespace(
            engine="CYCLES",
            object=SimpleNamespace(type="LIGHT", instance_type="NONE", instance_collection=None),
        )
        has_light_motion_blur = bool(cycles_ui.CYCLES_OBJECT_PT_motion_blur.poll(context))
    except Exception:
        has_light_motion_blur = False
    has_bqt = False
    try:
        # The bundled Qt wheels are loaded lazily by the existing wrapper.
        # Inspect the wrapper/operator entry instead of importing Qt during a query.
        if importlib.util.find_spec("blender_vfx_qt") is not None:
            bpy.ops.wm.blender_vfx_viewlayer_manager_show.get_rna_type()
            has_bqt = True
    except Exception:
        has_bqt = False

    capabilities: dict[str, bool] = {
        "deep_exr": has_deep_exr,
        "exr_overscan": has_exr_overscan,
        "atmosphere_volume": has_atmosphere_volume,
        "light_motion_blur": has_light_motion_blur,
        "shadow_color": has_shadow_color,
        "lightgroup_lobe_passes": has_lightgroup_lobe,
        "bqt": has_bqt,
    }

    is_icp = any((
        has_deep_exr,
        has_exr_overscan,
        has_atmosphere_volume,
        has_lightgroup_lobe,
    ))

    world_has_atmo_node = False
    if world is not None and world.node_tree is not None:
        for node in world.node_tree.nodes:
            if node.bl_idname == "ShaderNodeAtmosphereVolume":
                world_has_atmo_node = True
                break

    deep_info: dict[str, object] = {}
    if has_deep_exr and cycles is not None:
        deep_info = {
            "view_layer_use_deep": bool(getattr(vl, "use_deep", False)),
            "deep_simple_mode": bool(getattr(cycles, "deep_simple_mode", False)),
            "deep_tile_budget_mb": int(getattr(cycles, "deep_tile_budget_mb", 0)),
            "deep_max_samples": int(getattr(cycles, "deep_max_samples", 0)),
            "deep_merge_tolerance": float(getattr(img_settings, "deep_merge_tolerance", 0.0)),
            "deep_alpha_merge_tolerance": float(getattr(img_settings, "deep_alpha_merge_tolerance", 0.0)),
        }

    overscan_info: dict[str, object] = {}
    if has_exr_overscan and cycles is not None:
        overscan_info = {
            "use_overscan": bool(getattr(cycles, "use_overscan", False)),
            "overscan_mode": str(getattr(cycles, "overscan_mode", "")),
            "overscan_size": float(getattr(cycles, "overscan_size", 0.0)),
            "overscan_left": float(getattr(cycles, "overscan_left", 0.0)),
            "overscan_right": float(getattr(cycles, "overscan_right", 0.0)),
            "overscan_bottom": float(getattr(cycles, "overscan_bottom", 0.0)),
            "overscan_top": float(getattr(cycles, "overscan_top", 0.0)),
        }

    atmo_info: dict[str, object] = {
        "use_pass_atmosphere": bool(getattr(vl_cycles, "use_pass_atmosphere", False)) if vl_cycles is not None else False,
        "world_has_atmosphere_node": world_has_atmo_node,
    }

    lg_info: dict[str, object] = {
        "use_lightgroup_light_pass_aovs": (
            bool(getattr(vl_cycles, "use_lightgroup_light_pass_aovs", False))
            if vl_cycles is not None else False
        ),
        "lightgroup_count": len(vl.lightgroups),
    }

    active_scene: dict[str, object] = {
        "name": scene.name,
        "view_layer": vl.name,
        "render_engine": scene.render.engine,
        "file_format": img_settings.file_format,
        "deep_exr": deep_info,
        "exr_overscan": overscan_info,
        "atmosphere_volume": atmo_info,
        "lightgroup_lobe_passes": lg_info,
    }

    return Result(
        status="ok",
        blender_version=list(bpy.app.version),
        version_string=bpy.app.version_string,
        build_branch=_decode_bytes(getattr(bpy.app, "build_branch", b"")),
        build_hash=_decode_bytes(getattr(bpy.app, "build_hash", b"")),
        is_industrial_cg_platform=is_icp,
        capabilities=capabilities,
        active_scene=active_scene,
    )
