import flet as ft

class AddPage(ft.Column):
    def __init__(self, diet_controller, log_controller):
        super().__init__()
        self.diet_controller = diet_controller
        self.log_controller = log_controller
        
        # Give the diet controller a reference to this page so it can pass data back
        self.diet_controller.add_page = self
        
        self.expand = True
        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        
        # Keep track of what we just scanned
        self.current_ingredient = None

        # --- UI Components ---
        self.scan_btn = ft.ElevatedButton(
            "Scan Barcode", 
            icon=ft.icons.CAMERA_ALT,
            on_click=self.diet_controller.handle_scan_button_click,
            bgcolor=ft.colors.BLUE_500, color=ft.colors.WHITE,
            width=250, height=50
        )
        
        # The logging section (Hidden by default until something is scanned)
        self.food_name_text = ft.Text("", size=20, weight=ft.FontWeight.BOLD)
        self.food_macro_text = ft.Text("", size=14, color=ft.colors.GREY_400)
        self.weight_input = ft.TextField(label="Amount Eaten (grams)", width=200, keyboard_type=ft.KeyboardType.NUMBER)
        
        self.log_btn = ft.ElevatedButton(
            "Log to Diary", 
            icon=ft.icons.ADD_TASK,
            on_click=self.handle_log_click,
            bgcolor=ft.colors.GREEN_600, color=ft.colors.WHITE,
            width=200
        )
        
        self.logging_card = ft.Container(
            content=ft.Column([
                self.food_name_text,
                self.food_macro_text,
                self.weight_input,
                self.log_btn
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=20,
            bgcolor=ft.colors.SURFACE_VARIANT,
            border_radius=15,
            visible=False # Hidden initially
        )

        self.controls = [
            ft.Icon(ft.icons.QR_CODE_SCANNER, size=80, color=ft.colors.BLUE_400),
            ft.Text("Add Food", size=28, weight=ft.FontWeight.BOLD),
            self.scan_btn,
            ft.Divider(height=40),
            self.logging_card
        ]

    def show_scanned_ingredient(self, ingredient):
        """Called by DietController when a barcode is successfully processed."""
        self.current_ingredient = ingredient
        self.food_name_text.value = ingredient.name
        self.food_macro_text.value = f"{ingredient.energy_kcal} kcal | P: {ingredient.proteins_100g}g | C: {ingredient.carbohydrates_100g}g | F: {ingredient.fat_100g}g (per 100g)"
        
        self.weight_input.value = "" # Clear previous inputs
        self.logging_card.visible = True
        
        self.update() # Tell Flet to redraw the UI

    def handle_log_click(self, e):
        """Logs the food and hides the card."""
        if not self.current_ingredient:
            return
            
        try:
            weight = float(self.weight_input.value)
            if weight <= 0:
                raise ValueError
        except ValueError:
            print("❌ Please enter a valid number for grams.")
            return
            
        # Log it using the controller
        self.log_controller.log_ingredient(self.current_ingredient, weight)
        print(f"✅ Successfully logged {weight}g of {self.current_ingredient.name}!")
        
        # Reset UI
        self.logging_card.visible = False
        self.current_ingredient = None
        self.update()