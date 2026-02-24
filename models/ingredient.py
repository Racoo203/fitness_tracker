# models/ingredients.py
from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional
from .database import Base

class Ingredient(Base):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    barcode: Mapped[Optional[str]] = mapped_column(String(50), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(150))
    default_serving_grams: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Nutritional values per 100g
    energy_kcal: Mapped[Optional[float]] = mapped_column(Float)
    proteins_100g: Mapped[Optional[float]] = mapped_column(Float)
    carbohydrates_100g: Mapped[Optional[float]] = mapped_column(Float)
    fat_100g: Mapped[Optional[float]] = mapped_column(Float)
    
    # Optional Micros
    fiber_100g: Mapped[Optional[float]] = mapped_column(Float)
    sodium_100g: Mapped[Optional[float]] = mapped_column(Float)
    sugar_100g: Mapped[Optional[float]] = mapped_column(Float)

    def __repr__(self):
        return f"<Ingredient(name='{self.name}', barcode='{self.barcode}')>"