CyclesObjectSettings(PropertyGroup)
===================================

.. currentmodule:: bpy.types

base classes --- :class:`bpy_struct`, :class:`PropertyGroup`


.. class:: CyclesObjectSettings(PropertyGroup)

   .. attribute:: ao_distance

      AO distance used for approximate global illumination (0 means use world setting) (in [0.0, 3.4028234663852886e+38], default 0.0)

      :type: float

   .. attribute:: is_caustics_caster

      With refractive materials, generate approximate caustics in shadows of this object. Up to 10 bounces inside this object are taken into account. Lights, caster and receiver objects must have shadow caustics options set to enable this (default False)

      :type: bool

   .. attribute:: is_caustics_receiver

      Receive approximate caustics from refractive materials in shadows on this object. Lights, caster and receiver objects must have shadow caustics options set to enable this (default False)

      :type: bool

   .. attribute:: motion_steps

      Control accuracy of motion blur, more steps gives more memory usage (actual number of steps is 2^steps + 1, up to 129) (in [1, 7], default 1)

      :type: int

   .. attribute:: shadow_terminator_geometry_offset

      Offset rays from the surface to reduce shadow terminator artifact on low poly geometry. Only affects triangles at grazing angles to light (in [0.0, 1.0], default 0.10000000149011612)

      :type: float

   .. attribute:: shadow_terminator_offset

      Push the shadow terminator towards the light to hide artifacts on low poly geometry (in [0.0, 1.0], default 0.0)

      :type: float

   .. attribute:: use_camera_cull

      Allow this object and its duplicators to be culled by camera space culling (default False)

      :type: bool

   .. attribute:: use_deform_motion

      Use deformation motion blur for this object (default True)

      :type: bool

   .. attribute:: use_distance_cull

      Allow this object and its duplicators to be culled by distance from camera (default False)

      :type: bool

   .. attribute:: use_motion_blur

      Use motion blur for this object (default True)

      :type: bool

