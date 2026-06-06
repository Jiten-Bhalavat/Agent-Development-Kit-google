import uuid

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func

from database import Base


def _uuid():
    return str(uuid.uuid4())


class Movie(Base):
    __tablename__ = "movies"

    id = Column(String, primary_key=True, default=_uuid)
    title = Column(String, nullable=False)
    genre = Column(String, nullable=False)
    director = Column(String)
    year = Column(Integer)
    description = Column(Text)
    rating = Column(Float)


class UserWatch(Base):
    __tablename__ = "user_watches"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, nullable=False)
    movie_id = Column(String, ForeignKey("movies.id"), nullable=False)
    watched_at = Column(DateTime, server_default=func.now())
