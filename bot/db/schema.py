from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Movie(Base):
    __tablename__ = "movies"
    movie_id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    poster_url = Column(String, nullable=False)
    basic_info = Column(String, nullable=False)
    description = Column(String, nullable=False)
    links = Column(String, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    searches = relationship("SearchHistory", back_populates="movie")


class SearchHistory(Base):
    __tablename__ = "search_history"
    history_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.movie_id"), nullable=False)
    searched_at = Column(TIMESTAMP, server_default=func.now())
    movie = relationship("Movie", back_populates="searches")