from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Movie

router = APIRouter(prefix="/api/movies", tags=["movies"])


@router.get("/")
def list_movies(db: Session = Depends(get_db)):
    movies = db.query(Movie).order_by(Movie.rating.desc()).all()
    return [
        {
            "id": m.id,
            "title": m.title,
            "genre": m.genre,
            "director": m.director,
            "year": m.year,
            "description": m.description,
            "rating": m.rating,
        }
        for m in movies
    ]
