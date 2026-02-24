import math
from datetime import datetime, time, timedelta

class HealthMath:
    """Utility class for all biological and scheduling calculations."""

    @staticmethod
    def calculate_bmi(weight_kg: float, height_cm: float) -> float:
        """Calculates Body Mass Index."""
        if height_cm <= 0:
            return 0.0
        height_m = height_cm / 100.0
        return round(weight_kg / (height_m ** 2), 1)

    @staticmethod
    def calculate_bmr(weight_kg: float, height_cm: float, age_years: int, is_male: bool) -> float:
        """Calculates Basal Metabolic Rate using Mifflin-St Jeor equation."""
        base_bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age_years)
        if is_male:
            return round(base_bmr + 5, 0)
        else:
            return round(base_bmr - 161, 0)

    @staticmethod
    def calculate_rmr(bmr: float) -> float:
        """Calculates Resting Metabolic Rate (assumes sedentary multiplier of 1.2)."""
        return round(bmr * 1.2, 0)
    
    @staticmethod
    def calculate_macros(rmr_kcal: float) -> dict:
        """Calculates macro splits: 30% Protein, 40% Carbs, 30% Fats"""
        if rmr_kcal <= 0:
            return {"protein": 0.0, "carbs": 0.0, "fat": 0.0}
            
        return {
            "protein": round((rmr_kcal * 0.30) / 4, 1), # 4 kcal per gram
            "carbs": round((rmr_kcal * 0.40) / 4, 1),   # 4 kcal per gram
            "fat": round((rmr_kcal * 0.30) / 9, 1)      # 9 kcal per gram
        }

    @staticmethod
    def calculate_body_fat_navy(height_cm: float, neck_cm: float, waist_cm: float, hip_cm: float = 0.0, is_male: bool = True) -> float:
        """Calculates Body Fat Percentage using the U.S. Navy Method (Metric)."""
        if height_cm <= 0 or neck_cm <= 0 or waist_cm <= 0:
            return 0.0
            
        try:
            if is_male:
                # Male formula
                denominator = 1.0324 - 0.19077 * math.log10(waist_cm - neck_cm) + 0.15456 * math.log10(height_cm)
            else:
                # Female formula requires hip measurement
                if hip_cm <= 0:
                    return 0.0
                denominator = 1.29579 - 0.35004 * math.log10(waist_cm + hip_cm - neck_cm) + 0.22100 * math.log10(height_cm)
            
            bf_percentage = (495.0 / denominator) - 450.0
            return round(max(0.0, bf_percentage), 1) # Prevents negative body fat outputs
            
        except ValueError:
            # Catches math domain errors if log10 gets a negative number due to bad user input
            return 0.0

    @staticmethod
    def calculate_fasting_window(sleep_time: time) -> dict:
        """
        Calculates a 16-8 fasting window.
        Fasting starts 3 hours before sleep, rounded down to the nearest hour.
        Returns a dict with start and end times.
        """
        # Use a dummy date to allow timedelta math, which datetime.time doesn't support natively
        dummy_date = datetime.today()
        sleep_datetime = datetime.combine(dummy_date, sleep_time)
        
        # Fasting starts 3 hours before sleep
        exact_fast_start = sleep_datetime - timedelta(hours=3)
        
        # Round down to the nearest hour (e.g., 19:30 becomes 19:00)
        rounded_fast_start = exact_fast_start.replace(minute=0, second=0, microsecond=0)
        
        # Fasting ends 16 hours after it starts
        fast_end = rounded_fast_start + timedelta(hours=16)
        
        return {
            "fast_start": rounded_fast_start.time(),
            "fast_end": fast_end.time(),
            "eating_window_hours": 8,
            "fasting_window_hours": 16
        }