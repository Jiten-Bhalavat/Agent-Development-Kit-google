from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Movie, UserWatch
from recommendation_agent import get_recommendations

router = APIRouter(prefix="/api/ratings", tags=["ratings"])

DEFAULT_USER_ID = "user"


@router.get("/recommendations/user")
async def get_user_recommendations(db: Session = Depends(get_db)):
    """Return AI-powered recommendations personalized to what the user has watched.

    Every call queries the current watched state from the database, so
    recommendations update immediately after a movie is marked as watched.
    """
    # ── 1. Fetch current watched state ──────────────────────────────────────
    watches = (
        db.query(UserWatch).filter(UserWatch.user_id == DEFAULT_USER_ID).all()
    )
    watched_ids = {w.movie_id for w in watches}

    # ── 2. Split movie catalog into watched / available ──────────────────────
    all_movies = db.query(Movie).all()

    watched_movies = [
        {
            "title": m.title,
            "genre": m.genre,
            "director": m.director,
            "year": m.year,
        }
        for m in all_movies
        if m.id in watched_ids
    ]

    available_movies = [
        {
            "title": m.title,
            "genre": m.genre,
            "director": m.director,
            "year": m.year,
        }
        for m in all_movies
        if m.id not in watched_ids
    ]

    # ── 3. Ask the ADK agent for personalised recommendations ────────────────
    # Passing `watched_movies` ensures the agent tailors suggestions to the
    # user's taste and never re-recommends something already seen.
    recommendations = await get_recommendations(
        user_id=DEFAULT_USER_ID,
        watched_movies=watched_movies,
        available_movies=available_movies,
    )

    return {"recommendations": recommendations, "watched_count": len(watched_ids)}
