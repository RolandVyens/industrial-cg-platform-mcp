CyclesRenderLayerSettings(PropertyGroup)
========================================

.. currentmodule:: bpy.types

base classes --- :class:`bpy_struct`, :class:`PropertyGroup`


.. class:: CyclesRenderLayerSettings(PropertyGroup)

   .. attribute:: denoising_pass_follow_reflections

      Follow reflections for the denoising feature passes (default True)

      :type: bool

   .. attribute:: denoising_pass_use_albedo_roughness_weighting

      Use roughness-based weighting of the albedo for the denoising feature passes (default True)

      :type: bool

   .. attribute:: denoising_store_motion_passes

      Store the denoising motion passes, for temporal denoisers (default False)

      :type: bool

   .. attribute:: denoising_store_passes

      Store the denoising feature passes and the noisy image. The passes adapt to the denoiser selected for rendering (default False)

      :type: bool

   .. attribute:: pass_debug_sample_count

      Number of samples per pixel taken, divided by the maximum number of samples. To analyze adaptive sampling (default False)

      :type: bool

   .. attribute:: pass_render_time

      Reports time per pixel in milliseconds. Supported only on CPU render devices (default False)

      :type: bool

   .. attribute:: use_denoising

      Denoise the rendered image (default True)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_diffuse_all

      Enable all diffuse per-light-group light pass AOV variants (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_diffuse_combined

      Deliver diffuse per-light-group combined light pass AOV (default True)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_diffuse_direct

      Deliver diffuse per-light-group direct light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_diffuse_indirect

      Deliver diffuse per-light-group indirect light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_glossy_all

      Enable all glossy per-light-group light pass AOV variants (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_glossy_combined

      Deliver glossy per-light-group combined light pass AOV (default True)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_glossy_direct

      Deliver glossy per-light-group direct light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_glossy_indirect

      Deliver glossy per-light-group indirect light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_transmission_all

      Enable all transmission per-light-group light pass AOV variants (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_transmission_combined

      Deliver transmission per-light-group combined light pass AOV (default True)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_transmission_direct

      Deliver transmission per-light-group direct light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_transmission_indirect

      Deliver transmission per-light-group indirect light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_volume_all

      Enable all volume per-light-group light pass AOV variants (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_volume_combined

      Deliver volume per-light-group combined light pass AOV (default True)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_volume_direct

      Deliver volume per-light-group direct light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aov_volume_indirect

      Deliver volume per-light-group indirect light pass AOV (default False)

      :type: bool

   .. attribute:: use_lightgroup_light_pass_aovs

      Deliver per-light-group light pass AOVs (default False)

      :type: bool

   .. attribute:: use_pass_atmosphere

      Deliver the camera-visible atmosphere contribution and opacity matte (default False)

      :type: bool

   .. attribute:: use_pass_shadow_catcher

      Pass containing shadows and light which is to be multiplied into backdrop (default False)

      :type: bool

   .. attribute:: use_pass_volume_direct

      Deliver direct volumetric scattering pass (default False)

      :type: bool

   .. attribute:: use_pass_volume_indirect

      Deliver indirect volumetric scattering pass (default False)

      :type: bool

   .. attribute:: use_pass_volume_majorant

      Majorant transmittance of the volume (default False)

      :type: bool

   .. attribute:: use_pass_volume_scatter

      Contribution of paths that scattered in the volume at the primary ray (default False)

      :type: bool

   .. attribute:: use_pass_volume_transmit

      Contribution of paths that transmitted through the volume at the primary ray (default False)

      :type: bool

