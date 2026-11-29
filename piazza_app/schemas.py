from datetime import datetime
from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# this checks the format of the registration
class UserCreate(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=6)

class UserResponse(BaseModel):
    id: int
    email: str

    model_config = ConfigDict(from_attributes=True)

# checks the format of the login details

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# class PostCreate(BaseModel):
#     title: str = Field(min_length=1, max_length=100)
#     content: str = Field(min_length=1)

# class PostResponse(PostCreate):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     author_id: int

class Topic(str, Enum):
    politics = "Politics"
    health = "Health"
    sport = "Sport"
    tech = "Tech"

class PostCreate(BaseModel):
    title: str = Field(max_length=200)
    content: str
    topics: List[Topic] = Field(min_length=1)
    expires_in_minutes: int = Field(gt=0)

    @field_validator("title", "content")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must contain non-whitespace text")
        return value

    @field_validator("topics")
    @classmethod
    def remove_duplicate_topics(cls, value: List[Topic]) -> List[Topic]:
        return list(dict.fromkeys(value))

class PostResponse(BaseModel):
    id: int
    author_id: int
    author_email: str
    title: str
    content: str
    topics: List[Topic]
    created_at: datetime
    expires_at: datetime
    status: str
    likes: int
    dislikes: int
    comments: List[str] 

