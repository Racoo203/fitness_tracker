from sqlalchemy import Date, Float, Integer, Boolean, Time
from sqlalchemy.orm import Mapped, mapped_column
from datetime import date, time
from typing import Optional
from .database import Base

class BodyMetrics(Base):
    __tablename__ = "body_metrics"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    record_date: Mapped[date] = mapped_column(Date, unique=True, default=date.today)
    
    # Core Demographics
    age: Mapped[int] = mapped_column(Integer, default=30)
    is_male: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Measurements
    height_cm: Mapped[float] = mapped_column(Float, default=170.0)
    weight_kg: Mapped[float] = mapped_column(Float, default=70.0)
    target_body_fat_pct: Mapped[Optional[float]] = mapped_column(Float, default=15.0)
    neck_cm: Mapped[Optional[float]] = mapped_column(Float, default=35.0)
    waist_cm: Mapped[Optional[float]] = mapped_column(Float, default=80.0)
    hip_cm: Mapped[Optional[float]] = mapped_column(Float, default=0.0) 
    
    # Schedule
    wake_up_time: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    sleep_time: Mapped[Optional[time]] = mapped_column(Time, nullable=True)

    def __repr__(self):
        return f"<BodyMetrics(date='{self.record_date}', weight='{self.weight_kg}kg')>"