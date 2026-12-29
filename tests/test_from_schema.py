"""MetaContext.from_schema builds a complete context from a schema alone."""

from uop.meta.schemas import meta as m
from uop.meta.schemas.predefined import pkm_schema

PKM_CLASSES = {
    "File",
    "WebURL",
    "Folder",
    "DropboxInfo",
    "EvernoteInfo",
    "Address",
    "Phone",
    "Person",
}
CORE_CLASSES = {"PersistentObject", "DescribedComponent"}


def test_core_schema_alone():
    context = m.MetaContext.from_schema(m.core_schema)
    assert set(context.classes.by_name) == CORE_CLASSES
    assert len(context.roles.by_name) == len(m.core_schema.roles)


def test_required_schemas_are_included():
    context = m.MetaContext.from_schema(pkm_schema)
    assert set(context.classes.by_name) == PKM_CLASSES | CORE_CLASSES
    assert len(context.roles.by_name) == len(m.core_schema.roles)


def test_classes_get_inherited_attributes_first():
    context = m.MetaContext.from_schema(pkm_schema)
    person = context.classes.by_name["Person"]
    assert [a.name for a in person.attributes] == [
        "id",
        "createdAt",
        "description",
        "first_name",
        "last_name",
        "full_name",
        "email",
    ]


def test_schema_objects_are_not_modified():
    m.MetaContext.from_schema(pkm_schema)
    person = next(c for c in pkm_schema.classes if c.name == "Person")
    assert [a.name for a in person.attributes] == [
        "first_name",
        "last_name",
        "full_name",
        "email",
    ]


def test_subclass_gets_its_own_type():
    dataset = m.WorkingContext.from_schema(pkm_schema)
    assert type(dataset) is m.WorkingContext
    assert set(dataset.classes.by_name) == PKM_CLASSES | CORE_CLASSES
    dataset.configure(num_assocs=6)
    assert len(dataset.instances) == 10
