"""Field type introspection for pydantic models.

Gives the two views of a field's type that the rest of UOP maps to storage
types: the declared type with ``Optional`` removed (outer), and the item
type when the outer type is a container (inner).
"""

import types
from typing import Any, Union, get_args, get_origin

from pydantic import BaseModel

_CONTAINERS = (list, set, frozenset, tuple, dict)


def unwrap_annotation(annotation: Any) -> tuple[Any, Any]:
    """Return ``(inner, outer)`` for a field annotation.

    ``Optional[List[str]]`` gives ``(str, List[str])``; ``Dict[str, int]``
    gives ``(int, Dict[str, int])``; a plain ``str`` gives ``(str, str)``.
    """
    outer = annotation
    if get_origin(outer) in (Union, types.UnionType):
        non_none = [a for a in get_args(outer) if a is not type(None)]
        if len(non_none) == 1:
            outer = non_none[0]
    inner = outer
    if get_origin(outer) in _CONTAINERS:
        args = [a for a in get_args(outer) if a is not Ellipsis]
        if args:
            inner = args[-1]
    return inner, outer


def model_field_types(model: type[BaseModel]) -> dict[str, tuple[Any, Any]]:
    """Map each field name of ``model`` to its ``(inner, outer)`` types."""
    return {
        name: unwrap_annotation(info.annotation)
        for name, info in model.model_fields.items()
    }
