from pydantic import BaseModel, Field, field_validator #shapes expected back from the LLM

#pydantic writes __init__ when making classes
#BaseModel is a ready-made class from pydantic library, Prerequisite and Extraction class inherit from BaseModel

class Prerequisite(BaseModel):
    concept: str #one concept
    requires: str #the one concept depends on this

class Extraction(BaseModel):
    concepts: list[str] = Field(default_factory=list) #many concepts in a list
    prerequisites: list[Prerequisite] = Field(default_factory=list) #prerequisites is the Prerequisite class

#The drop_bad_items function drops malformed prerequisite entries so one bad item does not lose an entire section
    @field_validator("prerequisites", mode="before")
    @classmethod
    def drop_bad_items(cls, items):
        if not isinstance(items, list):
            return []
        return [item for item in items
                if isinstance(item, dict)
                and isinstance(item.get("concept"), str)
                and isinstance(item.get("requires"), str)]