from pydantic import BaseModel, Field #shapes expected back from the LLM

#pydantic writes __init__ when making classes
#BaseModel is a ready-made class from pydantic library, Prerequisite and Extraction class inherit from BaseModel

class Prerequisite(BaseModel):
    concept: str #one concept
    requires: str #the one concept depends on this

class Extraction(BaseModel):
    concepts: list[str] = Field(default_factory=list) #many concepts in a list
    prerequisites: list[Prerequisite] = Field(default_factory=list) #prerequisites is the Prerequisite class
    