import flet as ft
from datetime import datetime

class HomeDashboard(ft.Column):
    def __init__(self, user_controller, log_controller):
        super().__init__()
        self.user_controller = user_controller
        self.log_controller = log_controller
        
        self.expand = True
        self.scroll = ft.ScrollMode.AUTO
        self.spacing = 20

        # --- Dynamic UI Components ---
        # Calories
        self.kcal_ring = ft.ProgressRing(value=0, stroke_width=12, width=120, height=120, color=ft.colors.BLUE_500, bgcolor=ft.colors.BLUE_100)
        self.kcal_eaten_text = ft.Text("0", size=22, weight=ft.FontWeight.BOLD)
        self.kcal_goal_text = ft.Text("/ 0 kcal", size=12, color=ft.colors.GREY_400)
        
        # Fasting
        self.fasting_title = ft.Text("Fasting Window", weight=ft.FontWeight.BOLD)
        self.fasting_times = ft.Text("Starts: -- | Ends: --", size=12)

        # <-- NEW: 4-Pillar Interactive Elements
        self.fasting_check = ft.Checkbox(label="Goal Met", on_change=self.handle_habit_toggle)
        
        self.sleep_title = ft.Text("Sleep Schedule", weight=ft.FontWeight.BOLD)
        self.sleep_times = ft.Text("Bed: -- | Wake: --", size=12)
        self.sleep_check = ft.Checkbox(label="Goal Met", on_change=self.handle_habit_toggle)
        
        self.exercise_title = ft.Text("Exercise & Activity", weight=ft.FontWeight.BOLD)
        self.exercise_total = ft.Text("0 kcal burned", size=18, color=ft.colors.ORANGE_400, weight=ft.FontWeight.BOLD)
        self.exercise_input = ft.TextField(label="+ kcal", width=80, height=40, text_size=12, content_padding=5)
        self.exercise_add_btn = ft.IconButton(icon=ft.icons.ADD_CIRCLE, icon_color=ft.colors.ORANGE_400, on_click=self.handle_add_exercise)
        
        # Macros
        self.protein_bar = ft.ProgressBar(value=0, color=ft.colors.RED_400, bgcolor=ft.colors.with_opacity(0.2, ft.colors.RED_400))
        self.protein_text = ft.Text("0g / 0g", size=12, color=ft.colors.GREY_400)
        
        self.carbs_bar = ft.ProgressBar(value=0, color=ft.colors.ORANGE_400, bgcolor=ft.colors.with_opacity(0.2, ft.colors.ORANGE_400))
        self.carbs_text = ft.Text("0g / 0g", size=12, color=ft.colors.GREY_400)
        
        self.fats_bar = ft.ProgressBar(value=0, color=ft.colors.YELLOW_600, bgcolor=ft.colors.with_opacity(0.2, ft.colors.YELLOW_600))
        self.fats_text = ft.Text("0g / 0g", size=12, color=ft.colors.GREY_400)

        self.diary_list = ft.Column(spacing=10)

        self.calorie_chart = ft.BarChart(
            expand=True,
            tooltip_bgcolor=ft.colors.with_opacity(0.8, ft.colors.GREY_900),
            bottom_axis=ft.ChartAxis(labels=[]),
            horizontal_grid_lines=ft.ChartGridLines(color=ft.colors.GREY_800, width=1, dash_pattern=[3, 3])
        )
        
        self.weight_chart = ft.LineChart(
            expand=True,
            tooltip_bgcolor=ft.colors.with_opacity(0.8, ft.colors.GREY_900),
            bottom_axis=ft.ChartAxis(labels=[]),
            horizontal_grid_lines=ft.ChartGridLines(color=ft.colors.GREY_800, width=1, dash_pattern=[3, 3])
        )

        self.charts_section = ft.Row([
            ft.Container(
                content=ft.Column([ft.Text("7-Day Calorie Trend", weight=ft.FontWeight.BOLD), self.calorie_chart]),
                bgcolor=ft.colors.SURFACE_VARIANT, padding=15, border_radius=10, expand=1, height=250
            ),
            ft.Container(
                content=ft.Column([ft.Text("30-Day Weight Trend", weight=ft.FontWeight.BOLD), self.weight_chart]),
                bgcolor=ft.colors.SURFACE_VARIANT, padding=15, border_radius=10, expand=1, height=250
            )
        ], spacing=20)

        # Build the layout using the dynamic components
        self.controls = [
            self._build_header(),
            self._build_primary_metrics(),
            self._build_macro_stars(),
            
            ft.Divider(height=30),
            self.charts_section, # <-- ADDED CHARTS HERE
            
            ft.Divider(height=30),
            ft.Text("Today's Diary", size=20, weight=ft.FontWeight.BOLD),
            self.diary_list
        ]

    def _build_header(self):
        return ft.Row(
            controls=[
                ft.Text("Daily Dashboard", size=28, weight=ft.FontWeight.BOLD),
                ft.Text(datetime.today().strftime("%b %d, %Y"), size=16, color=ft.colors.GREY_400)
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

    def _build_primary_metrics(self):
        def make_card(content_list):
            return ft.Container(
                content=ft.Column(content_list, alignment=ft.MainAxisAlignment.CENTER),
                padding=20, bgcolor=ft.colors.SURFACE_VARIANT, border_radius=15, expand=1
            )

        # 1. Diet
        kcal_card = make_card([
            ft.Text("Diet Summary", weight=ft.FontWeight.BOLD),
            ft.Stack([
                self.kcal_ring,
                ft.Container(
                    content=ft.Column([self.kcal_eaten_text, self.kcal_goal_text], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    alignment=ft.alignment.center, width=120, height=120
                )
            ])
        ])

        # 2. Activity
        exercise_card = make_card([
            self.exercise_title,
            self.exercise_total,
            ft.Row([self.exercise_input, self.exercise_add_btn], alignment=ft.MainAxisAlignment.CENTER)
        ])

        # 3. Fasting
        fasting_card = make_card([
            self.fasting_title,
            self.fasting_times,
            self.fasting_check
        ])

        # 4. Sleep
        sleep_card = make_card([
            self.sleep_title,
            self.sleep_times,
            self.sleep_check
        ])

        return ft.Column([
            ft.Row([kcal_card, exercise_card], spacing=20),
            ft.Row([fasting_card, sleep_card], spacing=20)
        ], spacing=20)

    def _build_macro_stars(self):
        def macro_card(title, bar, text_label):
            return ft.Container(
                content=ft.Column([ft.Text(title, weight=ft.FontWeight.BOLD), bar, text_label]),
                padding=15, bgcolor=ft.colors.SURFACE_VARIANT, border_radius=10, expand=1
            )

        return ft.Row([
            macro_card("Protein", self.protein_bar, self.protein_text),
            macro_card("Carbs", self.carbs_bar, self.carbs_text),
            macro_card("Fats", self.fats_bar, self.fats_text),
        ], spacing=15)

    def refresh_data(self):
        """Pulls the latest data from the DB and updates the UI."""
        # --- 1. Fetch Latest Data ---
        goals = self.user_controller.get_calculated_goals()
        metrics = self.user_controller.get_latest_metrics() 
        consumed = self.log_controller.get_today_totals()
        
        # --- 2. Update Diet & Macros (Pillar 1) ---
        rmr_goal = goals.get("rmr_kcal", 0.0)
        macro_goals = goals.get("macros", {"protein": 0, "carbs": 0, "fat": 0}) 
        
        self.kcal_eaten_text.value = f"{consumed['kcal']:.0f}"
        self.kcal_goal_text.value = f"/ {rmr_goal:.0f} kcal"
        self.kcal_ring.value = min(1.0, consumed['kcal'] / rmr_goal) if rmr_goal > 0 else 0

        p_goal, c_goal, f_goal = macro_goals['protein'], macro_goals['carbs'], macro_goals['fat']

        if p_goal > 0:
            self.protein_bar.value = min(1.0, consumed['protein'] / p_goal)
            self.protein_text.value = f"{consumed['protein']:.0f}g / {p_goal:.0f}g"
            
            self.carbs_bar.value = min(1.0, consumed['carbs'] / c_goal)
            self.carbs_text.value = f"{consumed['carbs']:.0f}g / {c_goal:.0f}g"
            
            self.fats_bar.value = min(1.0, consumed['fat'] / f_goal)
            self.fats_text.value = f"{consumed['fat']:.0f}g / {f_goal:.0f}g"

        # --- 3. Update Activity (Pillar 2) ---
        self.exercise_total.value = f"{consumed.get('exercise_kcal', 0):.0f} kcal burned"

        # --- 4. Update Fasting (Pillar 3) ---
        self.fasting_check.value = consumed.get('met_fasting', False)
        if goals['fasting_window']:
            start = goals['fasting_window']['fast_start'].strftime("%I:%M %p")
            end = goals['fasting_window']['fast_end'].strftime("%I:%M %p")
            self.fasting_times.value = f"Starts: {start}\nEnds: {end}"
        else:
            self.fasting_times.value = "Please set sleep time in profile."

        # --- 5. Update Sleep (Pillar 4) ---
        self.sleep_check.value = consumed.get('met_sleep', False)
        if metrics.sleep_time and metrics.wake_up_time:
            bed = metrics.sleep_time.strftime("%I:%M %p")
            wake = metrics.wake_up_time.strftime("%I:%M %p")
            self.sleep_times.value = f"Bed: {bed}\nWake: {wake}"
        else:
            self.sleep_times.value = "Please set sleep time in profile."

        # --- 6. Update Historical Charts ---
        # 7-Day Calorie Bar Chart
        weekly_cals = self.log_controller.get_weekly_calories()
        bar_groups = []
        x_labels = []
        
        for i, day_data in enumerate(weekly_cals):
            bar_color = ft.colors.GREEN_400 if rmr_goal > 0 and day_data["kcal"] <= rmr_goal else ft.colors.ORANGE_400
            if day_data["kcal"] == 0: bar_color = ft.colors.GREY_700 
                
            bar_groups.append(
                ft.BarChartGroup(x=i, bar_rods=[ft.BarChartRod(from_y=0, to_y=day_data["kcal"], width=15, color=bar_color, tooltip=f"{day_data['kcal']} kcal")])
            )
            x_labels.append(ft.ChartAxisLabel(value=i, label=ft.Text(day_data["date"].strftime("%a"), size=10)))

        self.calorie_chart.bar_groups = bar_groups
        self.calorie_chart.bottom_axis.labels = x_labels
        self.calorie_chart.max_y = max(rmr_goal * 1.2, max([d["kcal"] for d in weekly_cals] + [1000])) 

        # 30-Day Weight Line Chart
        monthly_weight = self.user_controller.get_monthly_weight()
        data_points = []
        w_labels = []
        
        if monthly_weight:
            for i, record in enumerate(monthly_weight):
                data_points.append(ft.LineChartDataPoint(x=i, y=record["weight"], tooltip=f"{record['weight']} kg"))
                if i == 0 or i == len(monthly_weight) - 1 or i % 5 == 0:
                    w_labels.append(ft.ChartAxisLabel(value=i, label=ft.Text(record["date"].strftime("%b %d"), size=10)))

            self.weight_chart.data_series = [
                ft.LineChartData(data_points=data_points, stroke_width=3, color=ft.colors.BLUE_400, point=True)
            ]
            self.weight_chart.bottom_axis.labels = w_labels
            
            weights = [d["weight"] for d in monthly_weight]
            self.weight_chart.min_y = min(weights) - 2
            self.weight_chart.max_y = max(weights) + 2
        else:
            self.weight_chart.data_series = [] 

        # --- 7. Update Today's Diary ---
        self.diary_list.controls.clear()
        detailed_logs = self.log_controller.get_today_entries_detailed()

        if not detailed_logs:
            self.diary_list.controls.append(ft.Text("Nothing logged yet today.", color=ft.colors.GREY_500))
        else:
            for item in detailed_logs:
                delete_btn = ft.IconButton(
                    icon=ft.icons.DELETE_OUTLINE, 
                    icon_color=ft.colors.RED_400,
                    on_click=lambda e, eid=item['id']: self.delete_log(eid)
                )
                
                list_tile = ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(item['name'], weight=ft.FontWeight.BOLD),
                            ft.Text(f"{item['subtitle']} - {item['kcal']} kcal", size=12, color=ft.colors.GREY_400)
                        ], expand=True),
                        delete_btn
                    ]),
                    padding=10,
                    bgcolor=ft.colors.SURFACE_VARIANT,
                    border_radius=8
                )
                self.diary_list.controls.append(list_tile)

    def delete_log(self, entry_id: int):
        """Tells the controller to delete the log, then refreshes the screen."""
        self.log_controller.delete_log_entry(entry_id)
        # Re-run the data refresh so the rings and list update instantly!
        self.refresh_data() 
        if self.page:
            self.page.update()

    def handle_habit_toggle(self, e):
        """Saves the state of the Fasting and Sleep checkboxes."""
        self.log_controller.update_daily_habits(
            sleep=self.sleep_check.value,
            fasting=self.fasting_check.value
        )

    def handle_add_exercise(self, e):
        """Adds calories burned to today's total."""
        try:
            kcal = float(self.exercise_input.value)
            if kcal > 0:
                self.log_controller.update_daily_habits(exercise_add=kcal)
                self.exercise_input.value = ""
                self.refresh_data()
                if self.page: self.update()
        except ValueError:
            pass