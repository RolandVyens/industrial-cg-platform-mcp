CyclesWorldSettings(PropertyGroup)
==================================

.. currentmodule:: bpy.types

base classes --- :class:`bpy_struct`, :class:`PropertyGroup`


.. class:: CyclesWorldSettings(PropertyGroup)

   .. attribute:: is_caustics_light

      Generate approximate caustics in shadows of refractive surfaces. Lights, caster and receiver objects must have shadow caustics options set to enable this (default False)

      :type: bool

   .. attribute:: max_bounces

      Maximum number of bounces the background light will contribute to the render (in [0, 1024], default 1024)

      :type: int

   .. attribute:: sample_map_resolution

      Importance map size is resolution x resolution/2; higher values potentially produce less noise, at the cost of memory and speed (in [4, 8192], default 1024)

      :type: int

   .. attribute:: sampling_method

      How to sample the background light (default 'AUTOMATIC')

      :type: enum in ['NONE', 'AUTOMATIC', 'MANUAL']

   .. attribute:: shadow_color

      Color of shadows cast by the world background light (in [0.0, 1.0], default (0.0, 0.0, 0.0))

      :type: :class:`mathutils.Color`

   .. attribute:: use_shadows

      Enable shadow casting from the world (default True)

      :type: bool

   .. attribute:: volume_interpolation

      Interpolation method to use for volumes (default 'LINEAR')

      :type: enum in ['LINEAR', 'CUBIC']

   .. attribute:: volume_sampling

      Sampling method to use for volumes (default 'EQUIANGULAR')

      :type: enum in ['DISTANCE', 'EQUIANGULAR', 'MULTIPLE_IMPORTANCE']

   .. attribute:: volume_step_size

      Distance between volume shader samples when rendering the volume (lower values give more accurate and detailed results, but also increased render time) (in [1.0000000116860974e-07, 100000.0], default 1.0)

      :type: float

