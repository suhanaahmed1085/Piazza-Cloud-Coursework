from datetime import timezone
from typing import List, Optional

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from piazza_app.database import get_db
from piazza_app.models import Post, PostTopic, Reaction, User, utc_now, Comment
from piazza_app.schemas import (
    PostCreate,
    PostResponse,
    PostStatus,
    ReactionCounts,
    ReactionRequest,
    Topic,
    CommentCreate,
    CommentResponse,
)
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

def count_reactions(post: Post):
    likes = sum(1 for r in post.reactions if r.value == "like")
    dislikes = sum(1 for r in post.reactions if r.value == "dislike")
    return likes, dislikes

def to_comment_response(comment: Comment) -> CommentResponse:
    return CommentResponse(
        id=comment.id,
        post_id=comment.post_id,
        author_id=comment.author_id,
        author_email=comment.author.email,
        body=comment.body,
        created_at=comment.created_at.replace(tzinfo=timezone.utc),
    )


def to_post_response(post: Post) -> PostResponse:
    now = utc_now()
    likes, dislikes = count_reactions(post)
    return PostResponse(
        id=post.id,
        author_id=post.author_id,
        author_email=post.author.email,
        title=post.title,
        body=post.body,
        topics=[t.topic for t in post.topics],
        created_at=post.created_at.replace(tzinfo=timezone.utc),
        expires_at=post.expires_at.replace(tzinfo=timezone.utc),
        status=PostStatus.live if now < post.expires_at else PostStatus.expired,
        likes=likes,
        dislikes=dislikes,
        comments=[to_comment_response(c) for c in post.comments],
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
        body=post_data.body,
        author_id=current_user.id,
        created_at=now,
        expires_at=post_data.expires_at.replace(tzinfo=None),
        topics=[PostTopic(topic=t.value) for t in post_data.topics],
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return to_post_response(post)

@router.get("", response_model=List[PostResponse])
def list_posts(
    topic: Optional[Topic] = None,
    status: Optional[PostStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Post)

    if topic is not None:
        query = query.join(PostTopic).filter(PostTopic.topic == topic.value)

    now = utc_now()
    if status == PostStatus.live:
        query = query.filter(Post.expires_at > now)
    elif status == PostStatus.expired:
        query = query.filter(Post.expires_at <= now)

    posts = query.order_by(Post.id.desc()).all()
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

@router.put("/{post_id}/reaction", response_model=ReactionCounts)
def set_reaction(
    post_id: int,
    reaction_data: ReactionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 1. Does the post exist?
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # 2. Is it still live?
    if utc_now() >= post.expires_at:
        raise HTTPException(status_code=409, detail="Post has expired")

    # 3. Is the user reacting to their own post?
    if post.author_id == current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Authors cannot react to their own posts",
        )

    # 4. Create a new reaction, or replace the existing one
    reaction = db.get(Reaction, (post_id, current_user.id))
    if reaction is None:
        db.add(
            Reaction(
                post_id=post_id,
                user_id=current_user.id,
                value=reaction_data.value.value,
            )
        )
    else:
        reaction.value = reaction_data.value.value

    db.commit()
    db.refresh(post)

    likes, dislikes = count_reactions(post)
    return ReactionCounts(post_id=post.id, likes=likes, dislikes=dislikes)

@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=201)
def add_comment(
    post_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 1. Does the post exist?
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # 2. Is it still live?
    now = utc_now()
    if now >= post.expires_at:
        raise HTTPException(status_code=409, detail="Post has expired")

    # 3. Save the comment (authors may comment on their own posts)
    comment = Comment(
        post_id=post.id,
        author_id=current_user.id,
        body=comment_data.body,
        created_at=now,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return to_comment_response(comment)
