from datetime import timedelta, timezone
from typing import List, Optional

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from piazza_app.database import get_db
from piazza_app.models import Post, PostTopic, User, utc_now
from piazza_app.schemas import PostCreate, PostResponse, Topic
from piazza_app.tokens import decode_access_token

router = APIRouter(prefix="/posts", tags=["posts"])
bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=401,
        detail="Missing or invalid access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        user_id = decode_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized from None

    user = db.get(User, user_id)
    if user is None:
        raise unauthorized

    return user

def to_post_response(post: Post) -> PostResponse:
    now = utc_now()
    return PostResponse(
        id=post.id,
        author_id=post.author_id,
        author_email=post.author.email,
        title=post.title,
        content=post.content,
        topics=[t.topic for t in post.topics],
        created_at=post.created_at.replace(tzinfo=timezone.utc),
        expires_at=post.expires_at.replace(tzinfo=timezone.utc),
        status="Live" if now < post.expires_at else "Expired",
        likes=0,      # replaced when you build reactions
        dislikes=0,   # replaced when you build reactions
        comments=[],  # replaced when you build comments
    )

@router.post("", response_model=PostResponse, status_code=201)
def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = utc_now()
    post = Post(
        title=post_data.title,
        content=post_data.content,
        author_id=current_user.id,
        created_at=now,
        expires_at=now + timedelta(minutes=post_data.expires_in_minutes),
        topics=[PostTopic(topic=t.value) for t in post_data.topics],
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return to_post_response(post)

@router.get("", response_model=List[PostResponse])
def list_posts_by_topic(
    topic: Topic,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    posts = (
        db.query(Post)
        .join(PostTopic)
        .filter(PostTopic.topic == topic.value)
        .order_by(Post.id.desc())
        .all()
    )
    return [to_post_response(p) for p in posts]

@router.get("/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return to_post_response(post)
