"""Characterization tests for the uop-meta models.

These pin how the models behave today so the pydantic 2 upgrade can be
checked against them. Models are dumped with ``m.as_dict`` rather than a
pydantic method so the tests do not depend on the pydantic version.
"""

import pytest
from pydantic import ValidationError

from uop.meta.oid import oid_sep
from uop.meta.schemas import meta as m


def test_permissions_default():
    assert m.as_dict(m.MetaPermissions()) == dict(
        sys_defined=False, app_defined=False, modifiable=True, deletable=True
    )


def test_permissions_sys_wins_over_app():
    assert m.as_dict(m.MetaPermissions(sys_defined=True, app_defined=True)) == dict(
        sys_defined=True, app_defined=False, modifiable=False, deletable=False
    )


def test_permissions_app():
    assert m.as_dict(m.MetaPermissions(app_defined=True)) == dict(
        sys_defined=False, app_defined=True, modifiable=False, deletable=False
    )


def test_permission_subclasses():
    assert m.as_dict(m.SystemPermissions()) == dict(
        sys_defined=True, app_defined=False, modifiable=False, deletable=False
    )
    assert m.as_dict(m.AppPermissions()) == dict(
        sys_defined=False, app_defined=True, modifiable=False, deletable=False
    )


def test_optional_fields_default_to_none():
    assert m.OID.meta().class_id is None
    assert m.MetaClass(name="X").short_form is None
    db = m.as_dict(m.Database(tenancy="t"))
    assert (db["name"], db["host"], db["port"], db["args"]) == (None, None, None, {})
    assert m.MetaQuery(name="q").query is None
    assert m.as_dict(m.AttributeComponent()) == dict(
        attr_name="createdAt", operate=">", value=None
    )


def test_oid_str():
    assert str(m.OID.instance("abc")).startswith("abc" + oid_sep)


def test_metaclass_dump_keys():
    assert sorted(m.as_dict(m.MetaClass(name="X"))) == [
        "attributes",
        "description",
        "id",
        "instance_collection",
        "is_abstract",
        "mandatory_attributes",
        "name",
        "permissions",
        "short_form",
        "superclass",
    ]


def test_unknown_keyword_is_ignored():
    assert m.MetaClass(name="X", is_abstrat=True).is_abstract is False


def test_schema_requires_core():
    assert m.Schema(name="foo").requires_schemas == ["uop_core"]
    assert m.Schema(name="uop_core").requires_schemas == []


def test_query_components_keep_subclass_fields():
    q = m.AndQuery(components=[m.ClassComponent(cls_name="A")])
    assert type(q.components[0]) is m.ClassComponent
    assert m.as_dict(q) == dict(
        components=[dict(cls_name="A", include_subclasses=True, positive=True)],
        negated=False,
    )
    mq = m.MetaQuery(name="q", query=m.ClassComponent(cls_name="A"))
    assert m.as_dict(mq)["query"] == dict(
        cls_name="A", include_subclasses=True, positive=True
    )


def test_kind_is_class_level_not_a_field():
    assert m.TagsComponent(names=["a"]).kind == "tags"
    assert "kind" not in m.as_dict(m.AssociatedComponent(names=["a"]))


def test_metacontext_dump_excludes_children():
    assert sorted(m.as_dict(m.MetaContext())) == [
        "classes",
        "groups",
        "queries",
        "roles",
        "tags",
    ]
    assert m.MetaContext().classes is not m.MetaContext().classes


def test_equality_and_hash():
    a = m.Related(assoc_id="r", object_id="o", subject_id="s")
    b = m.Related(assoc_id="r", object_id="o", subject_id="s")
    assert a == b and len({a, b}) == 1
    assert hash(m.MetaTag(name="t", id="i")) == hash("i")


def test_uop_field_types_metaclass():
    assert m.extract_uop_field_types(m.MetaClass) == {
        "id": "str",
        "description": "str",
        "name": "str",
        "permissions": "json",
        "superclass": "str",
        "attributes": "json",
        "short_form": "json",
        "instance_collection": "str",
        "is_abstract": "bool",
        "mandatory_attributes": "json",
    }


def test_uop_field_types_related():
    assert m.extract_uop_field_types(m.Related) == dict(
        assoc_id="str", object_id="str", subject_id="str"
    )


def test_uop_field_types_tenant():
    # base_collections is Dict[str, str] and maps to "str" today.
    assert m.extract_uop_field_types(m.Tenant) == dict(
        id="str", name="str", base_collections="str"
    )


# Behaviour that changed with pydantic 2, accepted deliberately.


def test_numbers_are_not_coerced_to_str():
    with pytest.raises(ValidationError):
        m.User(name=5)


def test_nested_models_are_shared_not_copied():
    c = m.MetaClass(name="X")
    assert m.Schema(name="s", classes=[c]).classes[0] is c
