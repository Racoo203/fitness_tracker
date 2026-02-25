import flet as ft
from datetime import datetime

class UserPage(ft.Column):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.expand = True
        self.scroll = ft.ScrollMode.AUTO
        self.spacing = 20
        self.padding = 20

        # Create input fields
        self.age_input = ft.TextField(label="Age", width=100)
        self.gender_dropdown = ft.Dropdown(
            label="Gender", width=150,
            options=[ft.dropdown.Option("Male"), ft.dropdown.Option("Female")]
        )
        
        self.height_input = ft.TextField(label="Height (cm)", width=150)
        self.weight_input = ft.TextField(label="Weight (kg)", width=150)
        self.neck_input = ft.TextField(label="Neck (cm)", width=150)
        self.waist_input = ft.TextField(label="Waist (cm)", width=150)
        self.hip_input = ft.TextField(label="Hip (cm) *Female only", width=150)

        self.target_bf_input = ft.TextField(label="Target Body Fat %", width=150, hint_text="e.g. 15.0")
        
        self.wake_input = ft.TextField(label="Wake Time (HH:MM)", width=150, hint_text="06:00")
        self.sleep_input = ft.TextField(label="Sleep Time (HH:MM)", width=150, hint_text="22:30")

        # Labels to display calculated results
        self.display_bmi = ft.Text("BMI: --", size=16)
        self.display_bf = ft.Text("Body Fat: -- %", size=16)
        self.display_rmr = ft.Text("Daily Calorie Goal: -- kcal", size=16, weight=ft.FontWeight.BOLD)
        self.display_fasting = ft.Text("Fasting Window: --", size=16)

        self.journey_text = ft.Text("Goal: -- kg", size=16, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_400)
        self.journey_progress = ft.ProgressBar(value=0, color=ft.colors.BLUE_500, bgcolor=ft.colors.BLUE_100)
        self.journey_subtext = ft.Text("-- kg to go", size=12, color=ft.colors.GREY_400)

        self.controls = [
            ft.Text("User Profile & Body Metrics", size=28, weight=ft.FontWeight.BOLD),
            
            # Form Sections
            ft.Row([self.age_input, self.gender_dropdown]),
            ft.Row([self.height_input, self.weight_input]),
            ft.Row([self.neck_input, self.waist_input, self.hip_input]),
            ft.Row([self.wake_input, self.sleep_input, self.target_bf_input]),
            
            ft.ElevatedButton("Save & Calculate", on_click=self.save_clicked, width=200, bgcolor=ft.colors.BLUE_600, color=ft.colors.WHITE),
            
            ft.Divider(),
            
            # Results Section
            ft.Text("Your Health Targets", size=20, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=ft.Column([
                    self.display_bmi, self.display_bf, self.display_rmr, self.display_fasting,
                    ft.Divider(),
                    ft.Text("Weight Loss Journey", size=16, weight=ft.FontWeight.BOLD),
                    self.journey_text,
                    self.journey_progress,
                    self.journey_subtext
                ]),
                bgcolor=ft.colors.SURFACE_VARIANT,
                padding=15,
                border_radius=10
            )
        ]
        
        # Load existing data on startup
        self.load_data()

    def load_data(self):
        metrics = self.controller.get_latest_metrics()
        
        self.age_input.value = str(metrics.age)
        self.gender_dropdown.value = "Male" if metrics.is_male else "Female"
        self.height_input.value = str(metrics.height_cm)
        self.weight_input.value = str(metrics.weight_kg)
        self.neck_input.value = str(metrics.neck_cm)
        self.waist_input.value = str(metrics.waist_cm)
        self.hip_input.value = str(metrics.hip_cm)
        self.target_bf_input.value = str(metrics.target_body_fat_pct or 15.0)
        
        if metrics.wake_up_time:
            self.wake_input.value = metrics.wake_up_time.strftime("%H:%M")
        if metrics.sleep_time:
            self.sleep_input.value = metrics.sleep_time.strftime("%H:%M")
            
        self.update_display_metrics()

    def save_clicked(self, e):
        # Parse times
        wake_time = datetime.strptime(self.wake_input.value, "%H:%M").time() if self.wake_input.value else None
        sleep_time = datetime.strptime(self.sleep_input.value, "%H:%M").time() if self.sleep_input.value else None

        # Build dictionary of data
        data = {
            "age": int(self.age_input.value),
            "is_male": True if self.gender_dropdown.value == "Male" else False,
            "height_cm": float(self.height_input.value),
            "weight_kg": float(self.weight_input.value),
            "neck_cm": float(self.neck_input.value),
            "waist_cm": float(self.waist_input.value),
            "hip_cm": float(self.hip_input.value) if self.hip_input.value else 0.0,
            "target_body_fat_pct": float(self.target_bf_input.value) if self.target_bf_input.value else 15.0,
            "wake_up_time": wake_time,
            "sleep_time": sleep_time
        }
        
        # Save to DB
        self.controller.save_metrics(data)
        
        # Update the UI with new calculations
        self.update_display_metrics()
        self.update()

    def update_display_metrics(self):
        goals = self.controller.get_calculated_goals()
        
        self.display_bmi.value = f"BMI: {goals['bmi']}"
        self.display_bf.value = f"Body Fat: {goals['body_fat_pct']} %"
        self.display_rmr.value = f"Daily Calorie Goal: {goals['rmr_kcal']} kcal"
        
        if goals['fasting_window']:
            start = goals['fasting_window']['fast_start'].strftime("%I:%M %p")
            end = goals['fasting_window']['fast_end'].strftime("%I:%M %p")
            self.display_fasting.value = f"Fasting Window: {start} to {end}"

        target_wt = goals['target_weight']
        current_wt = float(self.weight_input.value) if self.weight_input.value else 0.0
        start_wt = goals['start_weight']
        
        self.journey_text.value = f"Target Weight: {target_wt} kg (at {goals['target_bf_pct']}% BF)"
        
        # Calculate progress percentage (avoiding division by zero)
        total_to_lose = start_wt - target_wt
        if total_to_lose > 0:
            lost_so_far = start_wt - current_wt
            progress_pct = max(0.0, min(1.0, lost_so_far / total_to_lose))
        else:
            progress_pct = 1.0 if current_wt <= target_wt else 0.0
            
        self.journey_progress.value = progress_pct
        self.journey_subtext.value = f"{max(0.0, round(current_wt - target_wt, 1))} kg remaining to reach goal"