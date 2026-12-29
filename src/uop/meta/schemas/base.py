from pydantic import BaseModel, ConfigDict


class EnumBaseModel(BaseModel):
    model_config = ConfigDict(use_enum_values=True)


BaseModel = EnumBaseModel
