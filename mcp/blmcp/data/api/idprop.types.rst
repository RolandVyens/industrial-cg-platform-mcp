ID Property Access (idprop.types)
=================================

.. module:: idprop.types

.. class:: IDPropertyArray

   An array of values with a fixed type, supporting indexing and slicing.

   .. method:: to_list()
   
      Return the array as a list.
   
      :return: The array as a list.
      :rtype: list[int] | list[float] | list[bool]


   .. attribute:: typecode

      The type of the data in the array {'f': float (32-bit), 'd': double (64-bit), 'i': int, 'b': bool}. Both 'f' and 'd' use Python's :class:`float` type but differ in storage precision.
      
      :type: Literal['f', 'd', 'i', 'b']


   .. details:: Special Methods

      .. method:: __getitem__(key)

         :param key: Index or key.
         :type key: int
         :rtype: float | int | bool

      .. method:: __getitem__(key)
         :noindex:

         :param key: Index or key.
         :type key: slice
         :rtype: list[float] | list[int] | list[bool]

      .. method:: __len__()

         :rtype: int

      .. method:: __repr__()

         :rtype: str

      .. method:: __setitem__(key, value)

         :param key: Index.
         :type key: int
         :param value: Value to assign.
         :type value: float | int | bool



.. class:: IDPropertyGroup

   A dictionary-like group of ID properties, supporting key access, iteration, and membership testing.
   
   .. note::
   
      Only supports a maximum of 1024 levels of nesting.

   .. method:: clear()
   
      Clear all members from this group.


   .. method:: get(key, default=None)
   
      Return the value for key, if it exists, else default.
   
      :param key: The key to look up.
      :type key: str
      :param default: Value to return if *key* is not found.
      :type default: Any
      :return: The value for the key, or *default* if not found.
      :rtype: Any


   .. method:: items()
   
      Return a view of the items in the group, behaves like dictionary method items.
   
      :return: A view of the items.
      :rtype: :class:`IDPropertyGroupViewItems`


   .. method:: keys()
   
      Return a view of the keys in the group.
   
      :return: A view of the keys.
      :rtype: :class:`IDPropertyGroupViewKeys`


   .. method:: pop(key, default)
   
      Remove an item from the group, returning a Python representation.
   
      :raises KeyError: When the item doesn't exist and no *default* is given.
   
      :param key: Name of item to remove.
      :type key: str
      :param default: Value to return when *key* isn't found (optional, a :exc:`KeyError` is raised when omitted and the key is not found).
      :type default: Any
      :return: A Python representation of the removed item, or *default*.
      :rtype: Any


   .. method:: to_dict()
   
      Return a purely Python version of the group.
   
      :return: A dictionary representation of the group.
      :rtype: dict[str, Any]


   .. method:: update(other)
   
      Update key-value pairs from *other*, overwriting existing keys.
   
      .. note::
   
         Unlike :meth:`dict.update`, keyword arguments are not supported.
   
      :param other: Updates the values in the group with this.
      :type other: :class:`IDPropertyGroup` | dict[str, Any]


   .. method:: values()
   
      Return the values associated with this group.
   
      :return: A view of the values.
      :rtype: :class:`IDPropertyGroupViewValues`


   .. attribute:: name

      The name of this Group.
      
      :type: str


   .. details:: Special Methods

      .. method:: __contains__(item)

         :param item: Item to test for membership.
         :type item: object
         :rtype: bool

      .. method:: __getitem__(key)

         :param key: Property name.
         :type key: str
         :rtype: Any

      .. method:: __hash__()

         :rtype: int

      .. method:: __iter__()

         :rtype: :class:`IDPropertyGroupIterKeys`

      .. method:: __len__()

         :rtype: int

      .. method:: __repr__()

         :rtype: str

      .. method:: __setitem__(key, value)

         :param key: Property name.
         :type key: str
         :param value: Value to assign.
         :type value: Any



.. class:: IDPropertyGroupIterItems

   Iterator over :class:`IDPropertyGroup` items (key/value pairs).

   .. details:: Special Methods

      .. method:: __eq__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __hash__()

         :rtype: int

      .. method:: __iter__()

         :rtype: :class:`IDPropertyGroupIterItems`

      .. method:: __ne__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __next__()

         :rtype: tuple[str, Any]

      .. method:: __repr__()

         :rtype: str

      .. method:: __str__()

         :rtype: str



.. class:: IDPropertyGroupIterKeys

   Iterator over :class:`IDPropertyGroup` keys.

   .. details:: Special Methods

      .. method:: __eq__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __hash__()

         :rtype: int

      .. method:: __iter__()

         :rtype: :class:`IDPropertyGroupIterKeys`

      .. method:: __ne__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __next__()

         :rtype: str

      .. method:: __repr__()

         :rtype: str

      .. method:: __str__()

         :rtype: str



.. class:: IDPropertyGroupIterValues

   Iterator over :class:`IDPropertyGroup` values.

   .. details:: Special Methods

      .. method:: __eq__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __hash__()

         :rtype: int

      .. method:: __iter__()

         :rtype: :class:`IDPropertyGroupIterValues`

      .. method:: __ne__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __next__()

         :rtype: Any

      .. method:: __repr__()

         :rtype: str

      .. method:: __str__()

         :rtype: str



.. class:: IDPropertyGroupViewItems

   A view of :class:`IDPropertyGroup` items as key/value pairs (supports ``len()``, ``in``, iteration, and ``reversed()``).

   .. details:: Special Methods

      .. method:: __contains__(item)

         :param item: Item to test for membership.
         :type item: object
         :rtype: bool

      .. method:: __eq__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __hash__()

         :rtype: int

      .. method:: __iter__()

         :rtype: :class:`IDPropertyGroupIterItems`

      .. method:: __len__()

         :rtype: int

      .. method:: __ne__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __repr__()

         :rtype: str

      .. method:: __str__()

         :rtype: str



.. class:: IDPropertyGroupViewKeys

   A view of :class:`IDPropertyGroup` keys (supports ``len()``, ``in``, iteration, and ``reversed()``).

   .. details:: Special Methods

      .. method:: __contains__(item)

         :param item: Item to test for membership.
         :type item: object
         :rtype: bool

      .. method:: __eq__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __hash__()

         :rtype: int

      .. method:: __iter__()

         :rtype: :class:`IDPropertyGroupIterKeys`

      .. method:: __len__()

         :rtype: int

      .. method:: __ne__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __repr__()

         :rtype: str

      .. method:: __str__()

         :rtype: str



.. class:: IDPropertyGroupViewValues

   A view of :class:`IDPropertyGroup` values (supports ``len()``, ``in``, iteration, and ``reversed()``).

   .. details:: Special Methods

      .. method:: __contains__(item)

         :param item: Item to test for membership.
         :type item: object
         :rtype: bool

      .. method:: __eq__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __hash__()

         :rtype: int

      .. method:: __iter__()

         :rtype: :class:`IDPropertyGroupIterValues`

      .. method:: __len__()

         :rtype: int

      .. method:: __ne__(other)

         :param other: The other operand.
         :type other: object
         :rtype: bool

      .. method:: __repr__()

         :rtype: str

      .. method:: __str__()

         :rtype: str



.. class:: IDPropertyUIManager

   Manages the UI data of an ID property, see :meth:`bpy.types.bpy_struct.id_properties_ui`.

   .. method:: as_dict()
   
      Return a dictionary of the property's RNA UI data. The fields in the
      returned dictionary and their types will depend on the property's type.
   
      :return: The property's UI data.
      :rtype: dict[str, Any]


   .. method:: clear()
   
      Remove the RNA UI data from this IDProperty.


   .. method:: update(*, subtype=None, min=None, max=None, soft_min=None, soft_max=None, precision=None, step=None, default=None, id_type=None, items=None, description=None)
   
      Update the RNA information of the IDProperty used for interaction and
      display in the user interface. The required types for many of the keyword
      arguments depend on the type of the property.
   
      :param subtype: Enumerator in :ref:`rna_enum_property_subtype_items`.
      :type subtype: str | None
      :param min: Minimum value (int & float properties).
      :type min: int | float | None
      :param max: Maximum value (int & float properties).
      :type max: int | float | None
      :param soft_min: Soft minimum value (int & float properties).
      :type soft_min: int | float | None
      :param soft_max: Soft maximum value (int & float properties).
      :type soft_max: int | float | None
      :param precision: Number of digits to display after the decimal point
         (float properties).
      :type precision: int | None
      :param step: Step used when dragging the value (int & float properties).
      :type step: int | float | None
      :param default: Default value, may be a sequence for array properties.
      :type default: Any
      :param id_type: Enumerator in :ref:`rna_enum_id_type_items` (ID properties).
      :type id_type: str | None
      :param items: Enum items (int properties),
         see :func:`bpy.props.EnumProperty` for the item format.
      :type items: Iterable[tuple[str, str, str] | tuple[str, str, str, int] | tuple[str, str, str, str | int, int] | None] | None
      :param description: Tooltip text.
      :type description: str | None


   .. method:: update_from(ui_manager_source, /)
   
      Copy UI data from an IDProperty in the source group to a property in this group.
      If the source property has no UI data, the target UI data will be reset if it exists.
   
      :param ui_manager_source: The UI manager to copy from.
      :type ui_manager_source: :class:`IDPropertyUIManager`
      :raises TypeError: If the types of the two properties don't match.


   .. details:: Special Methods

      .. method:: __hash__()

         :rtype: int

      .. method:: __repr__()

         :rtype: str



