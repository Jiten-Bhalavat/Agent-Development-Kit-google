# Chapter 13: Movie Recommendation Agent

A full-stack movie recommendation app powered by Google ADK and Gemini.

## What you'll learn

- Integrating an ADK agent inside a FastAPI REST API
- Using watched history as live context for personalized AI recommendations
- Why recommendations **must** query current state on every call (the core bug fix)

## The bug this example fixes

A common mistake is generating recommendations once and caching them, or building
the recommendation prompt without the user's watch history. This causes the "Mark
as Watched" button to have no effect on the suggestions. The fix is in
`routers/ratings.py`: every request to `GET /api/ratings/recommendations/user`
reads the current watched list from the database **before** calling the ADK agent,
so recommendations always reflect what the user has actually seen.

## Setup

```bash
cd 13-movie-recommendations
pip install -r requirements.txt
cp .env.example .env          # add your GOOGLE_API_KEY
uvicorn main:app --reload
```

Open http://localhost:8000 in your browser.

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/movies/` | All movies |
| GET | `/api/reviews/watched/` | All watched movie IDs for the user |
| GET | `/api/reviews/{id}/` | Watch status for a single movie |
| POST | `/api/reviews/{id}/watched` | Mark a movie as watched |
| GET | `/api/ratings/recommendations/user` | AI-powered personalized recommendations |

## Architecture

```
main.py                          FastAPI app + DB seeding
database.py                      SQLite via SQLAlchemy
models.py                        Movie + UserWatch tables
movie_data.py                    25 sample movies
routers/
  movies.py                      Movie catalog endpoint
  reviews.py                     Watched status endpoints
  ratings.py   ← KEY FILE        Recommendations (queries DB → ADK agent)
recommendation_agent/
  agent.py                       ADK Agent definition
  runner.py                      Async helper that runs the agent
frontend/
  index.html                     Single-page UI
```
