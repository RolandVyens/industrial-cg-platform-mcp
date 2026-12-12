CyclesLightSettings(PropertyGroup)
==================================

.. currentmodule:: bpy.types

base classes --- :class:`bpy_struct`, :class:`PropertyGroup`


.. class:: CyclesLightSettings(PropertyGroup)

   .. attribute:: is_caustics_light

      Generate approximate caustics in shadows of refractive surfaces. Lights, caster and receiver objects must have shadow caustics options set to enable this (default False)

      :type: bool

   .. attribute:: is_portal

      Use this area light to guide sampling of the background, note that this will make the light invisible (default False)

      :type: bool

   .. attribute:: max_bounces

      Maximum number of bounces the light will contribute to the render (in [0, 1024], default 1024)

      :type: int

   .. attribute:: use_multiple_importance_sampling

      Use multiple importance sampling for the light, reduces noise for area lights and sharp glossy materials (default True)

      :type: bool

