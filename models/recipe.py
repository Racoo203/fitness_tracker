# models/recipe.py
from sqlalchemy import String, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from .database import Base
from .ingredient import Ingredient

class RecipeIngredient(Base):
    """Association object to link Ingredients to Recipes with a specific weight."""
    __tablename__ = "recipe_ingredients"

    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id"), primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"), primary_key=True)
    weight_grams: Mapped[float] = mapped_column(Float)

    # Relationships
    ingredient: Mapped["Ingredient"] = relationship()

class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150))

    # How many meals does this batch yield? (e.g., 5.0)
    total_servings: Mapped[float] = mapped_column(Float, default=1.0)

    # A recipe has many ingredients
    ingredients: Mapped[List["RecipeIngredient"]] = relationship(cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Recipe(name='{self.name}')>"