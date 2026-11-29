from fastapi import FastAPI

from piazza_app.database import Base, engine
from piazza_app import models
from piazza_app.routers.auth import router as auth_router
from piazza_app.routers.posts import router as posts_router
from piazza_app.routers.topics import router as topics_router  # new

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(auth_router)
app.include_router(posts_router)
app.include_router(topics_router)  # new
