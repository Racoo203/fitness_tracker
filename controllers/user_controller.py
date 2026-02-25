from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from models.body_metrics import BodyMetrics
from utils.health_math import HealthMath

class UserController:
    def __init__(self, db_session: Session, page):
        self.db = db_session
        self.page = page

    def get_latest_metrics(self) -> BodyMetrics:
        """Fetches the absolute latest metrics using ID to bypass SQLite date bugs."""
        metrics = self.db.query(BodyMetrics).order_by(BodyMetrics.id.desc()).first()
        
        if not metrics:
            metrics = BodyMetrics(
                age=30, is_male=True, height_cm=170.0, weight_kg=70.0,
                neck_cm=35.0, waist_cm=80.0, hip_cm=0.0
            )
        return metrics

    def save_metrics(self, data: dict):
        """Saves metrics safely, creating a new row for a new day if needed."""
        metrics = self.db.query(BodyMetrics).order_by(BodyMetrics.id.desc()).first()
        today = date.today()
        
        # If the DB is empty, or the last entry was yesterday, create a new daily record
        if not metrics or metrics.record_date != today:
            metrics = BodyMetrics(record_date=today)
            self.db.add(metrics)
            
        # Update fields dynamically
        for key, value in data.items():
            setattr(metrics, key, value)
            
        self.db.commit()
        self.db.refresh(metrics)
        return metrics

    def get_calculated_goals(self) -> dict:
        """Uses HealthMath to calculate RMR, Macros, BMI, BF%, Fasting, and Goals."""
        metrics = self.get_latest_metrics()
        
        weight = metrics.weight_kg or 0.0
        height = metrics.height_cm or 0.0
        age = metrics.age or 30
        is_male = True if metrics.is_male is None else metrics.is_male
        target_bf = metrics.target_body_fat_pct or 15.0 # <-- NEW
        
        bmi = HealthMath.calculate_bmi(weight, height)
        bmr = HealthMath.calculate_bmr(weight, height, age, is_male)
        rmr = HealthMath.calculate_rmr(bmr)
        macros = HealthMath.calculate_macros(rmr) 
        
        bf = HealthMath.calculate_body_fat_navy(
            height, metrics.neck_cm or 0.0, metrics.waist_cm or 0.0, 
            metrics.hip_cm or 0.0, is_male
        )
        
        target_weight = HealthMath.calculate_target_weight(weight, bf, target_bf)
        
        # Find the highest weight ever recorded in the DB to use as the "Starting Point"
        from sqlalchemy import func
        start_weight_query = self.db.query(func.max(BodyMetrics.weight_kg)).scalar()
        start_weight = start_weight_query if start_weight_query else weight
        
        fasting = None
        if metrics.sleep_time:
            fasting = HealthMath.calculate_fasting_window(metrics.sleep_time)

        return {
            "bmi": bmi,
            "rmr_kcal": rmr,
            "macros": macros,
            "body_fat_pct": bf,
            "fasting_window": fasting,
            "target_bf_pct": target_bf,
            "target_weight": target_weight,
            "start_weight": start_weight
        }
    
    def get_monthly_weight(self) -> list:
        """Returns weight tracking points for the last 30 days."""
        today = date.today()
        start_date = today - timedelta(days=29)
        
        # Fetch metrics ordered by date
        metrics = self.db.query(BodyMetrics).filter(
            BodyMetrics.record_date >= start_date,
            BodyMetrics.weight_kg != None
        ).order_by(BodyMetrics.record_date.asc()).all()
        
        return [{"date": m.record_date, "weight": m.weight_kg} for m in metrics]