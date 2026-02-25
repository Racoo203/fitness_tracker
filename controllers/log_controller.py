from datetime import timedelta, date

from sqlalchemy.orm import Session

from models.daily_log import DailyLog, LogEntry
from models.ingredient import Ingredient
from models.recipe import Recipe, RecipeIngredient

class LogController:
    """Manages daily food logging, complex recipe math, and log editing."""

    def __init__(self, db_session: Session):
        self.db = db_session

    def get_or_create_today_log(self) -> DailyLog:
        today = date.today()
        daily_log = self.db.query(DailyLog).filter(DailyLog.log_date == today).first()
        if not daily_log:
            daily_log = DailyLog(log_date=today)
            self.db.add(daily_log)
            self.db.commit()
            self.db.refresh(daily_log)
        return daily_log

    def log_ingredient(self, ingredient: Ingredient, weight_grams: float):
        daily_log = self.get_or_create_today_log()
        entry = LogEntry(daily_log_id=daily_log.id, ingredient_id=ingredient.id, weight_grams=weight_grams)
        self.db.add(entry)
        self.db.commit()
        return entry

    def log_recipe(self, recipe: Recipe, servings_eaten: float):
        """Logs a Recipe. We reuse 'weight_grams' to store the number of servings eaten."""
        daily_log = self.get_or_create_today_log()
        entry = LogEntry(daily_log_id=daily_log.id, recipe_id=recipe.id, weight_grams=servings_eaten)
        self.db.add(entry)
        self.db.commit()
        return entry

    def delete_log_entry(self, entry_id: int):
        """Deletes a specific log entry from the database."""
        entry = self.db.query(LogEntry).get(entry_id)
        if entry:
            self.db.delete(entry)
            self.db.commit()

    def _calc_entry_macros(self, entry: LogEntry) -> dict:
        """Calculates the macros for a single log entry (Ingredient or Recipe)."""
        macros = {"kcal": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}

        # 1. Single Ingredient Math
        if entry.ingredient_id:
            ing = self.db.query(Ingredient).get(entry.ingredient_id)
            if ing:
                multiplier = entry.weight_grams / 100.0
                macros["kcal"] = (ing.energy_kcal or 0.0) * multiplier
                macros["protein"] = (ing.proteins_100g or 0.0) * multiplier
                macros["carbs"] = (ing.carbohydrates_100g or 0.0) * multiplier
                macros["fat"] = (ing.fat_100g or 0.0) * multiplier

        # 2. Complex Recipe Math
        elif entry.recipe_id:
            recipe = self.db.query(Recipe).get(entry.recipe_id)
            if recipe:
                recipe_totals = {"kcal": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}
                
                # Sum up all the ingredients in the batch
                for ri in recipe.ingredients:
                    ing = self.db.query(Ingredient).get(ri.ingredient_id)
                    if ing:
                        mult = ri.weight_grams / 100.0
                        recipe_totals["kcal"] += (ing.energy_kcal or 0.0) * mult
                        recipe_totals["protein"] += (ing.proteins_100g or 0.0) * mult
                        recipe_totals["carbs"] += (ing.carbohydrates_100g or 0.0) * mult
                        recipe_totals["fat"] += (ing.fat_100g or 0.0) * mult
                
                # Divide by total batch servings, multiply by servings actually eaten
                serving_multiplier = entry.weight_grams / recipe.total_servings if recipe.total_servings > 0 else 1
                macros["kcal"] = recipe_totals["kcal"] * serving_multiplier
                macros["protein"] = recipe_totals["protein"] * serving_multiplier
                macros["carbs"] = recipe_totals["carbs"] * serving_multiplier
                macros["fat"] = recipe_totals["fat"] * serving_multiplier

        return macros

    def get_today_totals(self) -> dict:
        """Sums up the macros and fetches daily habit statuses."""
        daily_log = self.get_or_create_today_log()
        entries = self.db.query(LogEntry).filter(LogEntry.daily_log_id == daily_log.id).all()
        
        totals = {"kcal": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}
        for entry in entries:
            entry_macros = self._calc_entry_macros(entry)
            for k in totals.keys():
                totals[k] += entry_macros[k]
                
        # <-- NEW: Include the habit states in the return dictionary
        return {
            "kcal": round(totals["kcal"], 1),
            "protein": round(totals["protein"], 1),
            "carbs": round(totals["carbs"], 1),
            "fat": round(totals["fat"], 1),
            "met_sleep": daily_log.met_sleep_goal,
            "met_fasting": daily_log.met_fasting_goal,
            "exercise_kcal": daily_log.exercise_kcal
        }

    def get_today_entries_detailed(self) -> list:
        """Returns a formatted list of today's items for the Dashboard UI."""
        daily_log = self.get_or_create_today_log()
        entries = self.db.query(LogEntry).filter(LogEntry.daily_log_id == daily_log.id).all()
        
        detailed_list = []
        for entry in entries:
            macros = self._calc_entry_macros(entry)
            
            if entry.ingredient_id:
                ing = self.db.query(Ingredient).get(entry.ingredient_id)
                name = ing.name if ing else "Unknown Food"
                subtitle = f"{entry.weight_grams}g"
            else:
                recipe = self.db.query(Recipe).get(entry.recipe_id)
                name = recipe.name if recipe else "Unknown Recipe"
                subtitle = f"{entry.weight_grams} servings"
                
            detailed_list.append({
                "id": entry.id,
                "name": name,
                "subtitle": subtitle,
                "kcal": round(macros["kcal"], 0)
            })
            
        return detailed_list

    def get_weekly_calories(self) -> list:
        """Returns daily calorie totals for the last 7 days."""
        today = date.today()
        start_date = today - timedelta(days=6)
        
        # Get all logs from the past week
        logs = self.db.query(DailyLog).filter(DailyLog.log_date >= start_date).all()
        log_dict = {log.log_date: log for log in logs}
        
        weekly_data = []
        for i in range(7):
            current_date = start_date + timedelta(days=i)
            total_kcal = 0.0
            
            if current_date in log_dict:
                entries = self.db.query(LogEntry).filter(LogEntry.daily_log_id == log_dict[current_date].id).all()
                for entry in entries:
                    total_kcal += self._calc_entry_macros(entry)["kcal"]
                    
            weekly_data.append({"date": current_date, "kcal": round(total_kcal, 0)})
            
        return weekly_data
    
    def update_daily_habits(self, sleep: bool = None, fasting: bool = None, exercise_add: float = None):
        """Updates the boolean habit goals and appends exercise calories."""
        daily_log = self.get_or_create_today_log()
        
        if sleep is not None:
            daily_log.met_sleep_goal = sleep
        if fasting is not None:
            daily_log.met_fasting_goal = fasting
        if exercise_add is not None:
            daily_log.exercise_kcal += exercise_add
            
        self.db.commit()