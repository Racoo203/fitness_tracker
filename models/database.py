# models/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# SQLite database file will be created in your project root
DATABASE_URL = "sqlite:///nutrition_tracker.db"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy 2.0 models."""
    pass

def init_db():
    import models.ingredient
    import models.recipe
    import models.body_metrics
    import models.daily_log
    
    """Creates all tables in the database."""
    Base.metadata.create_all(bind=engine)