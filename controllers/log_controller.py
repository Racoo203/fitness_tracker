from sqlalchemy.orm import Session
from datetime import date
from models.daily_log import DailyLog, LogEntry
from models.ingredient import Ingredient

class LogController:
    """Manages daily food logging and calculates daily nutritional totals."""

    def __init__(self, db_session: Session):
        self.db = db_session

    def get_or_create_today_log(self) -> DailyLog:
        """Fetches today's log, or creates a new one if it doesn't exist."""
        today = date.today()
        daily_log = self.db.query(DailyLog).filter(DailyLog.log_date == today).first()
        
        if not daily_log:
            daily_log = DailyLog(log_date=today)
            self.db.add(daily_log)
            self.db.commit()
            self.db.refresh(daily_log)
            
        return daily_log

    def log_ingredient(self, ingredient: Ingredient, weight_grams: float):
        """Adds a specific amount of an ingredient to today's log."""
        daily_log = self.get_or_create_today_log()
        
        entry = LogEntry(
            daily_log_id=daily_log.id,
            ingredient_id=ingredient.id,
            weight_grams=weight_grams
        )
        
        self.db.add(entry)
        self.db.commit()
        return entry

    def get_today_totals(self) -> dict:
        """Calculates the sum of all macros and calories logged today."""
        daily_log = self.get_or_create_today_log()
        totals = {"kcal": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}
        
        # <-- CRITICAL FIX: Query entries directly to bypass SQLAlchemy caching!
        entries = self.db.query(LogEntry).filter(LogEntry.daily_log_id == daily_log.id).all()
        
        for entry in entries:
            if entry.ingredient_id:
                ing = self.db.query(Ingredient).get(entry.ingredient_id)
                if ing:
                    multiplier = entry.weight_grams / 100.0
                    
                    totals["kcal"] += (ing.energy_kcal or 0.0) * multiplier
                    totals["protein"] += (ing.proteins_100g or 0.0) * multiplier
                    totals["carbs"] += (ing.carbohydrates_100g or 0.0) * multiplier
                    totals["fat"] += (ing.fat_100g or 0.0) * multiplier
                    
        return {k: round(v, 1) for k, v in totals.items()}