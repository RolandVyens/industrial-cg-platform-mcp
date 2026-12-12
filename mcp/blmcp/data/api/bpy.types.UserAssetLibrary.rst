UserAssetLibrary(bpy_struct)
============================

.. currentmodule:: bpy.types

base class --- :class:`bpy_struct`

.. toctree::
   :caption: Subclasses
   :maxdepth: 1

   bpy.types.PreferencesAssetLibrary.rst
   bpy.types.ProjectAssetLibrary.rst

.. class:: UserAssetLibrary(bpy_struct)

   Settings to define a reusable library for Asset Browsers to use

   .. attribute:: auth_token

      Personal authentication token, may be required by some asset libraries (default "", never None)

      :type: str

   .. attribute:: enabled

      Enable the asset library (default True)

      :type: bool

   .. attribute:: extension_id

      Identifier of the extension defining this asset library (repository module and package ID), empty for user defined libraries (default "", never None)

      :type: str

   .. attribute:: import_method

      Determine how the asset will be imported, unless overridden by the Asset Browser (default ``'PACK'``)

      :type: Literal[:ref:`rna_enum_asset_import_method_items`]

   .. data:: invalid_uuid

      If the UUID is invalid for the asset, the invalid string will be available here. (default "", readonly, never None)

      :type: str

   .. data:: is_project_defined

      Signifies if the asset library is defined by a project (default False, readonly)

      :type: bool

   .. attribute:: name

      Identifier (not necessarily unique) for the asset library (default "", never None)

      :type: str

   .. attribute:: remote_url

      Remote URL to the asset library (default "", never None)

      :type: str

   .. attribute:: use_auth_token

      Asset library requires an authentication token (default False)

      :type: bool

   .. attribute:: use_relative_path

      Use relative path when linking assets from this asset library (default True)

      :type: bool

   .. data:: use_remote_url

      Synchronize the asset library with a remote URL (default False, readonly)

      :type: bool

   .. data:: uuid

      The unique identifier for the asset library (default "", readonly, never None)

      :type: str

   .. method:: is_available()

      Check if this asset library can be used, this matches "enabled" except asset libraries defined by extensions also require their repository to be enabled

      :rtype: bool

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

   - :class:`AssetLibrary.user_library`
   - :class:`AssetLibraryCollection.active`
   - :class:`AssetLibraryCollection.new`
   - :class:`AssetLibraryCollection.remove`
   - :class:`PreferencesFilePaths.asset_libraries`

