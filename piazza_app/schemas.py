from datetime import datetime
from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from datetime import datetime, timezone
from pydantic import AwareDatetime, BaseModel, ConfigDict, EmailStr, Field, field_validator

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

class PostStatus(str, Enum):
    live = "Live"
    expired = "Expired"

class PostCreate(BaseModel):
    title: str = Field(max_length=200)
    body: str
    topics: List[Topic] = Field(min_length=1)
    expires_at: AwareDatetime  # rejects timestamps without a timezone (422)

    @field_validator("title", "body")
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

    @field_validator("expires_at")
    @classmethod
    def must_be_in_future(cls, value: datetime) -> datetime:
        value = value.astimezone(timezone.utc)
        if value <= datetime.now(timezone.utc):
            raise ValueError("must be later than the current time")
        return value


class CommentCreate(BaseModel):
    body: str

    @field_validator("body")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must contain non-whitespace text")
        return value

class CommentResponse(BaseModel):
    id: int
    post_id: int
    author_id: int
    author_email: str
    body: str
    created_at: datetime

class PostResponse(BaseModel):
    id: int
    author_id: int
    author_email: str
    title: str
    body: str
    topics: List[Topic]
    created_at: datetime
    expires_at: datetime
    status: PostStatus
    likes: int
    dislikes: int
    comments: List[CommentResponse]

class PostStatus(str, Enum):
    live = "Live"
    expired = "Expired"

class ReactionValue(str, Enum):
    like = "like"
    dislike = "dislike"

class ReactionRequest(BaseModel):
    value: ReactionValue  # anything else → 422

class ReactionCounts(BaseModel):
    post_id: int
    likes: int
    dislikes: int
