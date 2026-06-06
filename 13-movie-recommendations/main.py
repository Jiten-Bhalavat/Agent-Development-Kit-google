import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from database import Base, SessionLocal, engine
from models import Movie
from movie_data import SAMPLE_MOVIES
from routers import movies, ratings, reviews

load_dotenv()

app = FastAPI(title="Movie Recommendation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(movies.router)
app.include_router(reviews.router)
app.include_router(ratings.router)

app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/")
def serve_ui():
    return FileResponse("frontend/index.html")


def seed_database():
    """Populate the DB with sample movies on first run."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Movie).count() == 0:
            for data in SAMPLE_MOVIES:
                movie = Movie(id=str(uuid.uuid4()), **data)
                db.add(movie)
            db.commit()
            print(f"Seeded {len(SAMPLE_MOVIES)} movies into the database.")
    finally:
        db.close()


seed_database()
