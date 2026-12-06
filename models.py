from sqlalchemy import Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)

    destinations = relationship("Destination", back_populates="category")


class Destination(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    location = Column(String(150), nullable=False)
    why_hidden = Column(Text, nullable=False)
    image_url = Column(String(500), nullable=False)
    estimated_cost = Column(Integer, nullable=False)
    duration_days = Column(Integer, default=1)
    best_season = Column(String(100), nullable=False)
    distance = Column(String(100), nullable=False)
    nearby_attractions = Column(String(300), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)

    category = relationship("Category", back_populates="destinations")
    stats = relationship("DestinationStats", back_populates="destination", uselist=False, cascade="all, delete-orphan")
    gem_score = relationship("GemScore", back_populates="destination", uselist=False, cascade="all, delete-orphan")
    reviews = relationship("Reviews", back_populates="destination", cascade="all, delete-orphan")


class DestinationStats(Base):
    __tablename__ = "destination_stats"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), unique=True, nullable=False)
    popularity = Column(Float, default=25.0)
    crowd_level = Column(Float, default=20.0)
    uniqueness = Column(Float, default=80.0)
    accessibility = Column(Float, default=75.0)

    destination = relationship("Destination", back_populates="stats")


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=False)

    destination = relationship("Destination", back_populates="reviews")


class TravelPreferences(Base):
    __tablename__ = "travel_preferences"

    id = Column(Integer, primary_key=True, index=True)
    interest = Column(String(100), nullable=True)
    budget = Column(Integer, nullable=True)
    duration = Column(Integer, nullable=True)


class GemScore(Base):
    __tablename__ = "gem_scores"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), unique=True, nullable=False)
    quality_score = Column(Float, default=80.0)
    final_score = Column(Float, default=0.0)

    destination = relationship("Destination", back_populates="gem_score")

    def compute_score(self, stats: DestinationStats):
        low_popularity_score = 100.0 - stats.popularity
        low_crowd_score = 100.0 - stats.crowd_level
        score = (
            0.30 * self.quality_score
            + 0.25 * low_popularity_score
            + 0.20 * stats.uniqueness
            + 0.15 * stats.accessibility
            + 0.10 * low_crowd_score
        )
        self.final_score = round(score, 1)