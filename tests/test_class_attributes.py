"""A MetaClass holds its attributes directly, as a list of MetaAttribute.

Attributes have no id of their own: within a class they are identified by
name, and ``class_name`` records which class declares them.
"""

from types import SimpleNamespace

import pytest

from uop.meta.schemas import meta as m


class Recorder:
    def __init__(self):
        self.modified = []

    def modify(self, an_id, diffs):
        self.modified.append((an_id, diffs))


def attribute(name, class_name, type="string"):
    return m.MetaAttribute(name=name, type=type, class_name=class_name)


def test_random_class_owns_its_attributes():
    cls = m.MetaClass.random_class()
    assert cls.superclass == "PersistentObject"
    assert 2 <= len(cls.attributes) <= 8
    assert all(a.class_name == cls.name for a in cls.attributes)


def test_add_attribute_appends_and_returns_it():
    cls = m.MetaClass(name="C", attributes=[attribute("a", "C")])
    added = cls.add_attribute("b", "int", required=True)
    assert [a.name for a in cls.attributes] == ["a", "b"]
    assert (added.name, added.type, added.class_name, added.required) == (
        "b",
        "int",
        "C",
        True,
    )


def test_add_attribute_rejects_duplicate_name():
    cls = m.MetaClass(name="C", attributes=[attribute("a", "C")])
    with pytest.raises(Exception):
        cls.add_attribute("a", "int")


def test_get_changes_reports_added_attributes():
    mine = m.MetaClass(id="c1", name="C", attributes=[attribute("a", "C")])
    other = m.MetaClass(
        id="c1", name="C", attributes=[attribute("a", "C"), attribute("b", "C")]
    )
    changes = SimpleNamespace(classes=Recorder())
    mine.get_changes(other, changes)
    assert changes.classes.modified == [
        (
            "c1",
            {
                "attributes": [
                    m.as_dict(attribute("a", "C")),
                    m.as_dict(attribute("b", "C")),
                ]
            },
        )
    ]


def test_get_changes_is_silent_when_attributes_match():
    mine = m.MetaClass(id="c1", name="C", attributes=[attribute("a", "C")])
    other = m.MetaClass(id="c1", name="C", attributes=[attribute("a", "C")])
    changes = SimpleNamespace(classes=Recorder())
    mine.get_changes(other, changes)
    assert changes.classes.modified == []


def test_process_class_adds_inherited_attributes_first():
    context = m.MetaContext()
    parent = m.MetaClass(name="P", superclass="", attributes=[attribute("p", "P")])
    child = m.MetaClass(name="C", superclass="P", attributes=[attribute("c", "C")])
    context.add(parent)
    context.add(child)
    context.process_class(child)
    assert [a.name for a in child.attributes] == ["p", "c"]


def test_random_new_class_in_working_context():
    context = m.WorkingContext()
    context.add(
        m.MetaClass(
            name="PersistentObject",
            superclass="",
            attributes=[attribute("id", "PersistentObject", type="uuid")],
        )
    )
    cls = context.random_new_class()
    assert context.classes.by_name[cls.name] is cls
    assert cls.attributes[0].name == "id"
    assert all(a.class_name == cls.name for a in cls.attributes[1:])
    assert len(cls.attributes) >= 3
