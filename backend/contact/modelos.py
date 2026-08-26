from pydantic import BaseModel, Field


class ContactMessageDTO(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=200)
    message: str = Field(min_length=1, max_length=4000)


class ContactResponseDTO(BaseModel):
    message: str
