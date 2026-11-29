from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from piazza_app.database import Base

def utc_now():
    # Current UTC time, stored without timezone info because SQLite drops it anyway
    return datetime.now(timezone.utc).replace(tzinfo=None)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    reactions = relationship("Reaction", cascade="all, delete-orphan")
    comments = relationship("Comment", cascade="all, delete-orphan", order_by="Comment.id")

    author = relationship("User")
    topics = relationship("PostTopic", cascade="all, delete-orphan")

# a post can have several topics so its listed seperately

class PostTopic(Base):
    __tablename__ = "post_topics"

    post_id = Column(Integer, ForeignKey("posts.id"), primary_key=True)
    topic = Column(String(20), primary_key=True)

class Reaction(Base):
    __tablename__ = "reactions"

    post_id = Column(Integer, ForeignKey("posts.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    value = Column(String(10), nullable=False)  # "like" or "dislike"

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False)

    author = relationship("User")