from typing import Dict, List, Optional

from uop.meta.schemas import meta as m
from uop.meta.schemas.field_types import model_field_types, unwrap_annotation


def test_unwrap():
    assert unwrap_annotation(str) == (str, str)
    assert unwrap_annotation(Optional[str]) == (str, str)
    assert unwrap_annotation(str | None) == (str, str)
    assert unwrap_annotation(List[str]) == (str, List[str])
    assert unwrap_annotation(Optional[List[str]]) == (str, List[str])
    assert unwrap_annotation(Dict[str, int]) == (int, Dict[str, int])
    assert unwrap_annotation(dict) == (dict, dict)


def test_model_field_types():
    t = model_field_types(m.MetaClass)
    assert t["short_form"] == (str, List[str])
    assert t["permissions"] == (m.MetaPermissions, m.MetaPermissions)
    assert "kind" not in t
