import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Movie, UserWatch

router = APIRouter(prefix="/api/reviews", tags=["reviews"])

DEFAULT_USER_ID = "user"


@router.get("/watched/")
def get_watched_movie_ids(db: Session = Depends(get_db)):
    """Return all movie IDs the user has watched — used by the frontend to set button states."""
    watches = (
        db.query(UserWatch).filter(UserWatch.user_id == DEFAULT_USER_ID).all()
    )
    return {"watched_ids": [w.movie_id for w in watches]}


@router.get("/{movie_id}/")
def get_review(movie_id: str, db: Session = Depends(get_db)):
    watch = (
        db.query(UserWatch)
        .filter(UserWatch.movie_id == movie_id, UserWatch.user_id == DEFAULT_USER_ID)
        .first()
    )
    if not watch:
        return {"watched": False}
    return {"watched": True, "watched_at": watch.watched_at}


@router.post("/{movie_id}/watched")
def mark_as_watched(movie_id: str, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    existing = (
        db.query(UserWatch)
        .filter(UserWatch.movie_id == movie_id, UserWatch.user_id == DEFAULT_USER_ID)
        .first()
    )
    if existing:
        return {"message": "Already marked as watched", "movie_id": movie_id}

    watch = UserWatch(
        id=str(uuid.uuid4()),
        user_id=DEFAULT_USER_ID,
        movie_id=movie_id,
    )
    db.add(watch)
    db.commit()
    return {"message": "Movie marked as watched", "movie_id": movie_id}
