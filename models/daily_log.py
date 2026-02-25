# models/daily_log.py
from sqlalchemy import Date, ForeignKey, Float, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date
from typing import List, Optional
from .database import Base

class LogEntry(Base):
    """Tracks specific ingredients or recipes eaten in a day."""
    __tablename__ = "log_entries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    daily_log_id: Mapped[int] = mapped_column(ForeignKey("daily_logs.id"))
    
    # Can link to either a single ingredient or a whole recipe
    ingredient_id: Mapped[Optional[int]] = mapped_column(ForeignKey("ingredients.id"))
    recipe_id: Mapped[Optional[int]] = mapped_column(ForeignKey("recipes.id"))
    
    weight_grams: Mapped[float] = mapped_column(Float)

class DailyLog(Base):
    __tablename__ = "daily_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    log_date: Mapped[date] = mapped_column(Date, unique=True, default=date.today)
    
    met_sleep_goal: Mapped[bool] = mapped_column(Boolean, default=False)
    met_fasting_goal: Mapped[bool] = mapped_column(Boolean, default=False)
    exercise_kcal: Mapped[float] = mapped_column(Float, default=0.0)
    
    # One daily log has many entries
    entries: Mapped[List["LogEntry"]] = relationship(cascade="all, delete-orphan")

    def __repr__(self):
        return f"<DailyLog(date='{self.log_date}')>"