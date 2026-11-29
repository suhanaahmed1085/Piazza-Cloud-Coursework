from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from piazza_app.database import get_db
from piazza_app.models import Post, PostTopic, User, utc_now
from piazza_app.routers.posts import count_reactions, get_current_user, to_post_response
from piazza_app.schemas import PostResponse, Topic

router = APIRouter(prefix="/topics", tags=["topics"])

def pick_most_active(posts: List[Post]) -> Optional[Post]:
    if not posts:
        return None

    def ranking(post: Post):
        likes, dislikes = count_reactions(post)
        # Highest score, then newest, then lowest id
        return (likes + dislikes, post.created_at, -post.id)

    return max(posts, key=ranking)

@router.get("/{topic}/most-active", response_model=List[PostResponse])
def most_active(
    topic: Topic,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = utc_now()
    live_posts = (
        db.query(Post)
        .join(PostTopic)
        .filter(PostTopic.topic == topic.value, Post.expires_at > now)
        .all()
    )

    winner = pick_most_active(live_posts)
    if winner is None:
        return []
    return [to_post_response(winner)]
