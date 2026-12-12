CyclesRenderSettings(PropertyGroup)
===================================

.. currentmodule:: bpy.types

base classes --- :class:`bpy_struct`, :class:`PropertyGroup`


.. class:: CyclesRenderSettings(PropertyGroup)

   .. attribute:: adaptive_min_samples

      Minimum AA samples for adaptive sampling, to discover noisy features before stopping sampling. Zero for automatic setting based on noise threshold (in [0, 4096], default 0)

      :type: int

   .. attribute:: adaptive_threshold

      Noise level step to stop sampling at, lower values reduce noise at the cost of render time. Zero for automatic setting based on number of AA samples (in [0.0, 1.0], default 0.009999999776482582)

      :type: float

   .. attribute:: ao_bounces

      After this number of light bounces, use approximate global illumination. 0 disables this feature (in [0, 1024], default 1)

      :type: int

   .. attribute:: ao_bounces_render

      After this number of light bounces, use approximate global illumination. 0 disables this feature (in [0, 1024], default 1)

      :type: int

   .. attribute:: auto_scrambling_distance

      Automatically reduce the randomization between pixels to improve GPU rendering performance, at the cost of possible rendering artifacts (default False)

      :type: bool

   .. attribute:: bake_type

      Type of pass to bake (default 'COMBINED')

      :type: enum in ['COMBINED', 'AO', 'SHADOW', 'POSITION', 'NORMAL', 'UV', 'ROUGHNESS', 'EMIT', 'ENVIRONMENT', 'DIFFUSE', 'GLOSSY', 'TRANSMISSION']

   .. attribute:: blur_glossy

      Adaptively blur glossy shaders and image textures after blurry bounces, to reduce noise and improve texture cache efficiency at the cost of accuracy. Lower this value to render caustics (in [0.0, 10.0], default 1.0)

      :type: float

   .. attribute:: camera_cull_margin

      Margin for the camera space culling (in [0.0, 5.0], default 0.10000000149011612)

      :type: float

   .. attribute:: caustics_reflective

      Use reflective caustics, resulting in a brighter image (more noise but added realism) (default True)

      :type: bool

   .. attribute:: caustics_refractive

      Use refractive caustics, resulting in a brighter image (more noise but added realism) (default True)

      :type: bool

   .. attribute:: debug_bvh_layout

      BVH Layout (default 'EMBREE')

      :type: enum in ['BVH2', 'EMBREE']

   .. attribute:: debug_bvh_time_steps

      Split BVH primitives by this number of time steps to speed up render time in cost of memory (in [0, 16], default 0)

      :type: int

   .. attribute:: debug_bvh_type

      Choose between faster updates, or faster render (default 'DYNAMIC_BVH')

      :type: enum in ['DYNAMIC_BVH', 'STATIC_BVH']

   .. attribute:: debug_texture_cache_preserve_unused

      Preserve unused texture cache data, up to this amount of memory (in [0, 2147483647], default 0)

      :type: int

   .. attribute:: debug_use_compact_bvh

      Use compact BVH structure (uses less ram but renders slower) (default False)

      :type: bool

   .. attribute:: debug_use_cpu_avx2

      AVX2 (default True)

      :type: bool

   .. attribute:: debug_use_cpu_sse42

      SSE42 (default True)

      :type: bool

   .. attribute:: debug_use_cuda_adaptive_compile

      Compile the Cycles GPU kernel with only the feature set required for the current scene (default False)

      :type: bool

   .. attribute:: debug_use_hair_bvh

      Use special type BVH optimized for curves (uses more ram but renders faster) (default True)

      :type: bool

   .. attribute:: debug_use_hip_adaptive_compile

      Compile the Cycles GPU kernel with only the feature set required for the current scene (default False)

      :type: bool

   .. attribute:: debug_use_metal_adaptive_compile

      Compile the Cycles GPU kernel with only the feature set required for the current scene (default False)

      :type: bool

   .. attribute:: debug_use_optix_debug

      Load OptiX module in debug mode: lower logging verbosity level, enable validations, and lower optimization level (default False)

      :type: bool

   .. attribute:: debug_use_spatial_splits

      Use BVH spatial splits: longer builder time, faster render (default False)

      :type: bool

   .. attribute:: debug_use_texture_cache_eviction

      Evict unused tiles from the texture cache to free up memory (default True)

      :type: bool

   .. attribute:: deep_max_samples

      (Deprecated) Maximum number of deep samples to store per pixel (in [1, 256], default 64)

      :type: int

   .. attribute:: deep_simple_mode

      Reconstruct Deep surface and volume colors from undenoised Beauty instead of capturing native depth colors (default True)

      :type: bool

   .. attribute:: deep_tile_budget_mb

      Working memory budget for Deep processing on the rendering device, in MiB. Zero removes this quota limit; host memory and available device memory still apply (in [0, 65536], default 1024)

      :type: int

   .. attribute:: denoiser

      Denoise the image with the selected denoiser. For denoising the image after rendering (default '')

      :type: enum

   .. attribute:: denoising_input_passes

      Passes used by the denoiser to distinguish noise from shader and geometry detail (default 'RGB_ALBEDO_NORMAL')

      :type: enum in ['RGB', 'RGB_ALBEDO', 'RGB_ALBEDO_NORMAL']

   .. attribute:: denoising_prefilter

      Prefilter noisy guiding (albedo and normal) passes to improve denoising quality when using OpenImageDenoise (default 'ACCURATE')

      :type: enum in ['NONE', 'FAST', 'ACCURATE']

   .. attribute:: denoising_quality

      Overall denoising quality when using OpenImageDenoise (default 'HIGH')

      :type: enum in ['HIGH', 'BALANCED', 'FAST']

   .. attribute:: denoising_use_gpu

      Perform denoising on GPU devices configured in the system tab in the user preferences. This is significantly faster than on CPU, but requires additional GPU memory. When large scenes need more GPU memory, this option can be disabled (default False)

      :type: bool

   .. attribute:: device

      Device to use for rendering (default 'CPU')

      :type: enum in ['CPU', 'GPU']

   .. attribute:: dicing_camera

      Camera to use as reference point when subdividing geometry, useful to avoid crawling artifacts in animations when the scene camera is moving

      :type: :class:`bpy.types.Object`

   .. attribute:: dicing_rate

      Multiplier for per object adaptive subdivision size (in [0.10000000149011612, 1000.0], default 1.0)

      :type: float

   .. attribute:: diffuse_bounces

      Maximum number of diffuse reflection bounces, bounded by total maximum (in [0, 1024], default 4)

      :type: int

   .. attribute:: direct_light_sampling_type

      The type of strategy used for sampling direct light contributions (default 'MULTIPLE_IMPORTANCE_SAMPLING')

      :type: enum in ['MULTIPLE_IMPORTANCE_SAMPLING', 'FORWARD_PATH_TRACING', 'NEXT_EVENT_ESTIMATION']

   .. attribute:: distance_cull_margin

      Cull objects which are further away from camera than this distance (in [0.0, 3.4028234663852886e+38], default 50.0)

      :type: float

   .. attribute:: fast_gi_method

      Fast GI approximation method (default 'REPLACE')

      :type: enum in ['REPLACE', 'ADD']

   .. attribute:: film_exposure

      Image brightness scale (in [0.0, 4294967296.0], default 1.0)

      :type: float

   .. attribute:: film_transparent_glass

      Render transmissive surfaces as transparent, for compositing glass over another background (default False)

      :type: bool

   .. attribute:: film_transparent_roughness

      For transparent transmission, keep surfaces with roughness above the threshold opaque (in [0.0, 1.0], default 0.10000000149011612)

      :type: float

   .. attribute:: filter_width

      Pixel filter width (in [0.009999999776482582, 10.0], default 1.5)

      :type: float

   .. attribute:: glossy_bounces

      Maximum number of glossy reflection bounces, bounded by total maximum (in [0, 1024], default 4)

      :type: int

   .. attribute:: guiding_directional_sampling_type

      Type of the directional sampling used for guiding (default 'RIS')

      :type: enum in ['MIS', 'RIS', 'ROUGHNESS']

   .. attribute:: guiding_distribution_type

      Type of representation for the guiding distribution (default 'PARALLAX_AWARE_VMM')

      :type: enum in ['PARALLAX_AWARE_VMM', 'DIRECTIONAL_QUAD_TREE', 'VMM']

   .. attribute:: guiding_roughness_threshold

      The minimal roughness value of a material to apply guiding (in [0.0, 1.0], default 0.05000000074505806)

      :type: float

   .. attribute:: guiding_training_samples

      The maximum number of samples used for training path guiding. Higher samples lead to more accurate guiding, however may also unnecessarily slow down rendering once guiding is accurate enough. A value of 0 will continue training until the last sample (in [0, 2147483647], default 128)

      :type: int

   .. attribute:: light_sampling_threshold

      Probabilistically terminate light samples when the light contribution is below this threshold (more noise but faster rendering). Zero disables the test and never ignores lights (in [0.0, 1.0], default 0.009999999776482582)

      :type: float

   .. attribute:: max_bounces

      Total maximum number of bounces (in [0, 1024], default 12)

      :type: int

   .. attribute:: max_subdivisions

      Stop subdividing when this level is reached even if the dicing rate would produce finer tessellation (in [0, 16], default 12)

      :type: int

   .. attribute:: min_light_bounces

      Minimum number of light bounces. Setting this higher reduces noise in the first bounces, but can also be less efficient for more complex geometry like curves and volumes (in [0, 1024], default 0)

      :type: int

   .. attribute:: min_transparent_bounces

      Minimum number of transparent bounces. Setting this higher reduces noise in the first bounces, but can also be less efficient for more complex geometry like curves and volumes (in [0, 1024], default 0)

      :type: int

   .. attribute:: offscreen_dicing_scale

      Multiplier for dicing rate of geometry outside of the camera view. The dicing rate of objects is gradually increased the further they are outside the camera view. Lower values provide higher quality reflections and shadows for off screen objects, while higher values use less memory (in [1.0, 3.4028234663852886e+38], default 4.0)

      :type: float

   .. attribute:: overscan_bottom

      Additional overscan pixels to render on the bottom side (in [0, 1048576], default 0)

      :type: int

   .. attribute:: overscan_left

      Additional overscan pixels to render on the left side, set all sides to 0 to disable (in [0, 1048576], default 0)

      :type: int

   .. attribute:: overscan_mode

      How overscan padding is controlled (default 'PERCENTAGE')

      :type: enum in ['PERCENTAGE', 'PIXELS']

   .. attribute:: overscan_right

      Additional overscan pixels to render on the right side (in [0, 1048576], default 0)

      :type: int

   .. attribute:: overscan_size

      Percentage of render size to add as overscan to the internal render buffers, set to 0 to disable (in [0.0, 100.0], default 0.0)

      :type: float

   .. attribute:: overscan_top

      Additional overscan pixels to render on the top side (in [0, 1048576], default 0)

      :type: int

   .. attribute:: pixel_filter_type

      Pixel filter type (default 'BLACKMAN_HARRIS')

      :type: enum in ['BOX', 'GAUSSIAN', 'BLACKMAN_HARRIS']

   .. attribute:: preview_adaptive_min_samples

      Minimum AA samples for adaptive sampling, to discover noisy features before stopping sampling. Zero for automatic setting based on noise threshold, for viewport renders (in [0, 4096], default 0)

      :type: int

   .. attribute:: preview_adaptive_threshold

      Noise level step to stop sampling at, lower values reduce noise at the cost of render time. Zero for automatic setting based on number of AA samples, for viewport renders (in [0.0, 1.0], default 0.10000000149011612)

      :type: float

   .. attribute:: preview_denoiser

      Denoise the image after each preview update with the selected denoiser (default '')

      :type: enum

   .. attribute:: preview_denoising_input_passes

      Passes used by the denoiser to distinguish noise from shader and geometry detail (default 'RGB_ALBEDO')

      :type: enum in ['RGB', 'RGB_ALBEDO', 'RGB_ALBEDO_NORMAL']

   .. attribute:: preview_denoising_prefilter

      Prefilter noisy guiding (albedo and normal) passes to improve denoising quality when using OpenImageDenoise (default 'FAST')

      :type: enum in ['NONE', 'FAST', 'ACCURATE']

   .. attribute:: preview_denoising_quality

      Overall denoising quality when using OpenImageDenoise (default 'BALANCED')

      :type: enum in ['HIGH', 'BALANCED', 'FAST']

   .. attribute:: preview_denoising_start_sample

      Sample to start denoising the preview at (in [0, 16777216], default 1)

      :type: int

   .. attribute:: preview_denoising_upscale_quality

      Overall upscale factor and denoising quality when using DLSS (default 'BALANCED')

      :type: enum in ['NONE', 'QUALITY', 'BALANCED', 'PERFORMANCE', 'ULTRA_PERFORMANCE']

   .. attribute:: preview_denoising_use_gpu

      Perform denoising on GPU devices configured in the system tab in the user preferences. This is significantly faster than on CPU, but requires additional GPU memory. When large scenes need more GPU memory, this option can be disabled (default True)

      :type: bool

   .. attribute:: preview_dicing_rate

      Multiplier for per object adaptive subdivision size in the viewport (in [0.10000000149011612, 1000.0], default 8.0)

      :type: float

   .. attribute:: preview_pause

      Deprecated, this has no effect anymore. Use RegionView3D.pause_render instead (default False)

      :type: bool

   .. attribute:: preview_samples

      Number of samples to render in the viewport, unlimited if 0 (in [0, 16777216], default 1024)

      :type: int

   .. attribute:: preview_scrambling_distance

      Uses the Scrambling Distance value for the viewport. Faster but may flicker (default False)

      :type: bool

   .. attribute:: rolling_shutter_duration

      Scanline "exposure" time for the rolling shutter effect (in [0.0, 1.0], default 0.10000000149011612)

      :type: float

   .. attribute:: rolling_shutter_type

      Type of rolling shutter effect matching CMOS-based cameras (default 'NONE')

      :type: enum in ['NONE', 'TOP']

   .. attribute:: sample_clamp_direct

      If non-zero, the maximum value for a direct sample, higher values will be scaled down to avoid too much noise and slow convergence at the cost of accuracy (in [0.0, 100000000.0], default 0.0)

      :type: float

   .. attribute:: sample_clamp_indirect

      If non-zero, the maximum value for an indirect sample, higher values will be scaled down to avoid too much noise and slow convergence at the cost of accuracy (in [0.0, 100000000.0], default 10.0)

      :type: float

   .. attribute:: sample_offset

      0-based index of sample to start rendering from (in [0, 16777216], default 0)

      :type: int

   .. attribute:: sample_subset_length

      The number of samples to render in this subset (in [1, 16777216], default 2048)

      :type: int

   .. attribute:: samples

      Number of samples to render for each pixel (in [1, 16777216], default 4096)

      :type: int

   .. attribute:: sampling_pattern

      Random sampling pattern used by the integrator (default '')

      :type: enum

   .. attribute:: scrambling_distance

      Reduce randomization between pixels to improve GPU rendering performance, at the cost of possible rendering artifacts if set too low (in [0.0, 3.4028234663852886e+38], default 1.0)

      :type: float

   .. attribute:: seed

      Seed value for integrator to get different noise patterns (in [0, 2147483647], default 0)

      :type: int

   .. attribute:: shading_system

      Use Open Shading Language (default False)

      :type: bool

   .. attribute:: surface_guiding_probability

      The probability of guiding a direction on a surface (in [0.0, 1.0], default 0.5)

      :type: float

   .. attribute:: texture_limit

      Limit texture size used by viewport rendering (default 'OFF')

      :type: enum in ['OFF', '128', '256', '512', '1024', '2048', '4096', '8192']

   .. attribute:: texture_limit_render

      Limit texture size used by final rendering (default 'OFF')

      :type: enum in ['OFF', '128', '256', '512', '1024', '2048', '4096', '8192']

   .. attribute:: texture_resolution

      Scale factor for texture resolution used by viewport rendering (in [9.999999747378752e-06, 1.0], default 1.0)

      :type: float

   .. attribute:: texture_resolution_render

      Scale factor for texture resolution used by final rendering (in [9.999999747378752e-06, 1.0], default 1.0)

      :type: float

   .. attribute:: tile_size

      Render high resolution images in tiles of this size, to reduce memory usage. Tiles are cached to disk while rendering to save memory (in [8, 8192], default 2048)

      :type: int

   .. attribute:: time_limit

      Limit the render time (excluding synchronization time). Zero disables the limit (in [0.0, 3.4028234663852886e+38], default 0.0)

      :type: float

   .. attribute:: transmission_bounces

      Maximum number of transmission bounces, bounded by total maximum (in [0, 1024], default 12)

      :type: int

   .. attribute:: transparent_max_bounces

      Maximum number of transparent bounces. This is independent of maximum number of other bounces (in [0, 1024], default 8)

      :type: int

   .. attribute:: use_adaptive_sampling

      Automatically reduce the number of samples per pixel based on estimated noise level (default True)

      :type: bool

   .. attribute:: use_animated_seed

      Use different seed values (and hence noise patterns) at different frames (default False)

      :type: bool

   .. attribute:: use_auto_tile

      Deprecated, tiling is always enabled (default True)

      :type: bool

   .. attribute:: use_camera_cull

      Allow objects to be culled based on the camera frustum (default False)

      :type: bool

   .. attribute:: use_denoising

      Denoise the rendered image (default True)

      :type: bool

   .. attribute:: use_deterministic_guiding

      Makes path guiding deterministic which means renderings will be reproducible with the same pixel values every time. This feature slows down training (default True)

      :type: bool

   .. attribute:: use_distance_cull

      Allow objects to be culled based on the distance from camera (default False)

      :type: bool

   .. attribute:: use_fast_gi

      Approximate diffuse indirect light with background tinted ambient occlusion. This provides fast alternative to full global illumination, for interactive viewport rendering or final renders with reduced quality (default False)

      :type: bool

   .. attribute:: use_guiding

      Use path guiding for sampling paths. Path guiding incrementally learns the light distribution of the scene and guides path into directions with high direct and indirect light contributions (default False)

      :type: bool

   .. attribute:: use_guiding_direct_light

      Consider the contribution of directly visible light sources during guiding (default True)

      :type: bool

   .. attribute:: use_guiding_mis_weights

      Use the MIS weight to weight the contribution of directly visible light sources during guiding (default True)

      :type: bool

   .. attribute:: use_layer_samples

      How to use per view layer sample settings (default 'USE')

      :type: enum in ['USE', 'BOUNDED', 'IGNORE']

   .. attribute:: use_light_tree

      Sample multiple lights more efficiently based on estimated contribution at every shading point (default True)

      :type: bool

   .. attribute:: use_overscan

      Internally render past the image border for EXR output while keeping viewport rendering on the native camera frame (default False)

      :type: bool

   .. attribute:: use_pixel_jitter

      Use Pixel Jitter (default False)

      :type: bool

   .. attribute:: use_preview_adaptive_sampling

      Automatically reduce the number of samples per pixel based on estimated noise level, for viewport renders (default True)

      :type: bool

   .. attribute:: use_preview_denoising

      Denoise the image in the 3D viewport (default False)

      :type: bool

   .. attribute:: use_sample_subset

      Render a subset of the specified max samples. Typically used for distributed rendering across multiple devices (default False)

      :type: bool

   .. attribute:: use_surface_guiding

      Use guiding when sampling directions on a surface (default True)

      :type: bool

   .. attribute:: use_volume_guiding

      Use guiding when sampling directions inside a volume (default True)

      :type: bool

   .. attribute:: volume_biased

      Default volume rendering uses null scattering, which is unbiased and has less artifacts, but could be noisier. Biased option uses ray marching, with controls for steps size and max steps (default False)

      :type: bool

   .. attribute:: volume_bounces

      Maximum number of volumetric scattering events (in [0, 1024], default 0)

      :type: int

   .. attribute:: volume_guiding_probability

      The probability of guiding a direction inside a volume (in [0.0, 1.0], default 0.5)

      :type: float

   .. attribute:: volume_max_steps

      Maximum number of steps through the volume before giving up, to avoid extremely long render times with big objects or small step sizes (in [2, 65536], default 1024)

      :type: int

   .. attribute:: volume_preview_step_rate

      Globally adjust detail for volume rendering, on top of automatically estimated step size. Higher values reduce render time, lower values render with more detail (in [0.009999999776482582, 100.0], default 1.0)

      :type: float

   .. attribute:: volume_step_rate

      Globally adjust detail for volume rendering, on top of automatically estimated step size. Higher values reduce render time, lower values render with more detail (in [0.009999999776482582, 100.0], default 1.0)

      :type: float

