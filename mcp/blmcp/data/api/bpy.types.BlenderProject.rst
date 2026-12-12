BlenderProject(bpy_struct)
==========================

.. currentmodule:: bpy.types

base class --- :class:`bpy_struct`


.. class:: BlenderProject(bpy_struct)


   .. attribute:: active_asset_library

      Index of the asset library being edited in the Project Settings UI (in [-inf, inf], default 0)

      :type: int

   .. attribute:: active_variable_index

      Index of the currently active variable in the UI (in [-inf, inf], default 0)

      :type: int

   .. data:: asset_libraries

      (default None, readonly)

      :type: :class:`ProjectAssetLibraryCollection`\ [:class:`ProjectAssetLibrary`]

   .. attribute:: is_dirty

      Whether the project has unsaved changes (default False)

      :type: bool

   .. attribute:: name

      The project's name (default "", never None)

      :type: str

   .. attribute:: ocio_config

      OpenColorIO configuration to use for this project (default ``'BLENDER'``)

      - ``BLENDER``
        Blender -- The default Blender OpenColorIO configuration. Works with both ACES workflows and Blender specific views and color spaces.
      - ``ACES_2_0_STUDIO``
        ACES 2.0 Studio -- Academy Color Encoding System 2.0, Studio Config v4.0.0. Less compatible with existing assets and add-ons, but more consistent with other applications using the same configuration.
      - ``ACES_1_3_STUDIO``
        ACES 1.3 Studio -- Academy Color Encoding System 1.3, Studio Config v2.2.0. Less compatible with existing assets and add-ons, but more consistent with other applications using the same configuration.
      - ``PATH``
        Path -- OpenColorIO configuration from a file path or ocio:// URI.

      :type: Literal['BLENDER', 'ACES_2_0_STUDIO', 'ACES_1_3_STUDIO', 'PATH']

   .. attribute:: ocio_config_path

      Path to the OpenColorIO configuration to use for this project. May be an absolute file path, project relative path with {project_root}, or an ocio:// built-in OpenColorIO config (default "", never None, Supports `template expressions <https://docs.blender.org/manual/en/5.3/files/file_paths.html#path-templates>`_)

      :type: str

   .. data:: root_path

      The path to the root folder of the project (default "", readonly, never None)

      :type: str

   .. attribute:: splash_image_path

      Image to show in the splash screen for this project. Expected size is 1000x500 pixels (default "", never None, Supports `template expressions <https://docs.blender.org/manual/en/5.3/files/file_paths.html#path-templates>`_)

      :type: str

   .. data:: variables

      The variables in this project (default None, readonly)

      :type: :class:`ProjectVariables`\ [:class:`ProjectVariable`]

   .. classmethod:: bl_rna_get_subclass(id, default=None, /)
   
      :param id: The RNA type identifier.
      :type id: str
      :param default: The value to return when not found.
      :type default: :class:`bpy.types.Struct` | None
      :return: The RNA type or default when not found.
      :rtype: :class:`bpy.types.Struct`


   .. classmethod:: bl_rna_get_subclass_py(id, default=None, /)
   
      :param id: The RNA type identifier.
      :type id: str
      :param default: The value to return when not found.
      :type default: type | None
      :return: The class or default when not found.
      :rtype: type


Inherited Properties
--------------------

.. hlist::
   :columns: 2

   - :class:`bpy_struct.id_data`

Inherited Functions
-------------------

.. hlist::
   :columns: 2

   - :class:`bpy_struct.as_pointer`
   - :class:`bpy_struct.driver_add`
   - :class:`bpy_struct.driver_remove`
   - :class:`bpy_struct.get`
   - :class:`bpy_struct.id_properties_clear`
   - :class:`bpy_struct.id_properties_ensure`
   - :class:`bpy_struct.id_properties_ui`
   - :class:`bpy_struct.is_property_hidden`
   - :class:`bpy_struct.is_property_overridable_library`
   - :class:`bpy_struct.is_property_readonly`
   - :class:`bpy_struct.is_property_set`
   - :class:`bpy_struct.items`
   - :class:`bpy_struct.keyframe_delete`
   - :class:`bpy_struct.keyframe_insert`
   - :class:`bpy_struct.keys`
   - :class:`bpy_struct.path_from_id`
   - :class:`bpy_struct.path_from_module`
   - :class:`bpy_struct.path_resolve`
   - :class:`bpy_struct.pop`
   - :class:`bpy_struct.property_overridable_library_set`
   - :class:`bpy_struct.property_unset`
   - :class:`bpy_struct.rna_ancestors`
   - :class:`bpy_struct.type_recast`
   - :class:`bpy_struct.values`

References
----------

.. hlist::
   :columns: 2

   - :class:`BlendData.project`

