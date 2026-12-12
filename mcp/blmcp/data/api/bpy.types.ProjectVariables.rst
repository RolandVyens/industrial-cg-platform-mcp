ProjectVariables(bpy_prop_collection)
=====================================

.. currentmodule:: bpy.types

base class --- :class:`bpy_prop_collection`


.. class:: ProjectVariables(bpy_prop_collection)

   Collection of project variables

   .. method:: new(name, *, type='STRING')

      Add a new variable to the project

      :param name: Name, Name of the new variable (never None)
      :type name: str
      :param type: Variable Type, The data type of the variable (optional)
      :type type: Literal[:ref:`rna_enum_project_variable_type_items`]
      :return: Newly created project variable
      :rtype: :class:`ProjectVariable` | None

   .. method:: remove(variable)

      Remove a variable from the project

      :param variable: Variable, The variable to remove
      :type variable: :class:`ProjectVariable` | None

   .. method:: move(from_index, to_index)

      Move a variable from one position to another in the list of variables

      :param from_index: From Index, The index of the variable to move (in [0, inf])
      :type from_index: int
      :param to_index: To Index, The index to move the variable to (in [0, inf])
      :type to_index: int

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

   - :class:`BlenderProject.variables`

