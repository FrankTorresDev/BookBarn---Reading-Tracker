from pydantic import BaseModel, ConfigDict


class AuthorResponse(BaseModel):
    author_id: int
    open_library_id: str
    name: str

    model_config = ConfigDict(from_attributes=True)