import flet as ft

class AddPage(ft.Column):
    def __init__(self, diet_controller, log_controller):
        super().__init__()
        self.diet_controller = diet_controller
        self.log_controller = log_controller
        
        # Link this page to the diet controller to receive scanned items
        self.diet_controller.add_page = self
        
        self.expand = True
        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.spacing = 20
        
        self.current_ingredient = None

        # --- 1. Top Section: Scanner & Food Info ---
        self.scan_btn = ft.ElevatedButton(
            "Scan Barcode", icon=ft.icons.CAMERA_ALT,
            on_click=self.diet_controller.handle_scan_button_click,
            bgcolor=ft.colors.BLUE_500, color=ft.colors.WHITE,
            width=250, height=50
        )
        
        self.food_name_text = ft.Text("No item scanned", size=20, weight=ft.FontWeight.BOLD)
        self.food_macro_text = ft.Text("Scan an item to begin.", size=14, color=ft.colors.GREY_400)

        # --- 2. Tab 1: Log to Diary (Meal Deals & Singles) ---
        self.log_weight_input = ft.TextField(label="Amount Eaten (grams/ml)", width=200, keyboard_type=ft.KeyboardType.NUMBER)
        self.log_btn = ft.ElevatedButton("Log to Diary", icon=ft.icons.ADD_TASK, on_click=self.handle_log_click, bgcolor=ft.colors.GREEN_600, color=ft.colors.WHITE)
        
        self.tab_log = ft.Tab(
            text="Log to Diary",
            content=ft.Container(
                content=ft.Column([self.log_weight_input, self.log_btn], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20),
                padding=20
            )
        )

        # --- 3. Tab 2: Recipe Builder (Meal Prep) ---
        self.recipe_weight_input = ft.TextField(label="Batch Amount Used (grams)", width=200, keyboard_type=ft.KeyboardType.NUMBER)
        self.add_to_cart_btn = ft.ElevatedButton("Add to Recipe Cart", icon=ft.icons.ADD_SHOPPING_CART, on_click=self.handle_add_to_cart)
        
        # Cart Display Area
        self.cart_list_ui = ft.Column() # Holds the list of added ingredients
        self.recipe_name_input = ft.TextField(label="Recipe Name (e.g., Tuna Patties)", expand=True)
        self.recipe_servings_input = ft.TextField(label="Total Meals it Yields", width=150, keyboard_type=ft.KeyboardType.NUMBER, value="1")
        self.save_recipe_btn = ft.ElevatedButton("Save Recipe", icon=ft.icons.SAVE, on_click=self.handle_save_recipe, bgcolor=ft.colors.ORANGE_600, color=ft.colors.WHITE)

        self.tab_recipe = ft.Tab(
            text="Recipe Builder",
            content=ft.Container(
                content=ft.Column([
                    ft.Row([self.recipe_weight_input, self.add_to_cart_btn], alignment=ft.MainAxisAlignment.CENTER),
                    ft.Divider(),
                    ft.Text("Current Recipe Cart:", weight=ft.FontWeight.BOLD),
                    self.cart_list_ui, # Injected list of items
                    ft.Row([self.recipe_name_input, self.recipe_servings_input]),
                    self.save_recipe_btn
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                padding=20
            )
        )

        # Main Tabs Container
        self.action_tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[self.tab_log, self.tab_recipe],
            expand=1,
            visible=False # Hidden until an item is scanned
        )

        # Build Main Layout
        self.controls = [
            ft.Icon(ft.icons.QR_CODE_SCANNER, size=60, color=ft.colors.BLUE_400),
            self.scan_btn,
            ft.Divider(),
            self.food_name_text,
            self.food_macro_text,
            self.action_tabs
        ]

    def show_scanned_ingredient(self, ingredient):
        """Triggered by the Controller when an item is scanned."""
        self.current_ingredient = ingredient
        self.food_name_text.value = ingredient.name
        self.food_macro_text.value = f"{ingredient.energy_kcal} kcal | P: {ingredient.proteins_100g}g | C: {ingredient.carbohydrates_100g}g | F: {ingredient.fat_100g}g (per 100g)"
        
        # --- AUTO-LOGGING LOGIC (Example 1) ---
        # If the DB/API provided a package weight, pre-fill the inputs!
        if ingredient.default_serving_grams:
            self.log_weight_input.value = str(ingredient.default_serving_grams)
            self.recipe_weight_input.value = str(ingredient.default_serving_grams)
        else:
            self.log_weight_input.value = ""
            self.recipe_weight_input.value = ""
        
        self.action_tabs.visible = True
        if self.page:
            self.update()

    def handle_log_click(self, e):
        """Logs a single item directly to the diary."""
        if not self.current_ingredient: return
        try:
            weight = float(self.log_weight_input.value)
        except ValueError:
            return # Ignore bad input
            
        self.log_controller.log_ingredient(self.current_ingredient, weight)
        
        # Reset UI
        self.action_tabs.visible = False
        self.food_name_text.value = f"✅ Logged {weight}g of {self.current_ingredient.name}!"
        self.current_ingredient = None
        if self.page: self.update()

    def handle_add_to_cart(self, e):
        """Adds the scanned item to the Recipe Cart."""
        if not self.current_ingredient: return
        try:
            weight = float(self.recipe_weight_input.value)
        except ValueError:
            return
            
        self.diet_controller.add_to_recipe_cart(self.current_ingredient, weight)
        self.refresh_cart_ui()
        
        # Keep UI open so they can scan the next ingredient
        self.log_weight_input.value = ""
        self.recipe_weight_input.value = ""
        self.current_ingredient = None
        self.food_name_text.value = "Scan next ingredient..."
        if self.page: self.update()

    def refresh_cart_ui(self):
        """Rebuilds the visual list of items currently in the cart."""
        cart_items = self.diet_controller.get_cart_contents()
        self.cart_list_ui.controls.clear()
        
        for item in cart_items:
            ing = item['ingredient']
            weight = item['weight_grams']
            self.cart_list_ui.controls.append(
                ft.Text(f"• {weight}g of {ing.name}", size=14)
            )

    def handle_save_recipe(self, e):
        """Commits the entire cart to the database as a new Recipe."""
        name = self.recipe_name_input.value
        try:
            servings = float(self.recipe_servings_input.value)
        except ValueError:
            servings = 1.0
            
        recipe = self.diet_controller.save_recipe(name, servings)
        
        if recipe:
            # Reset the Recipe Builder UI
            self.recipe_name_input.value = ""
            self.recipe_servings_input.value = "1"
            self.refresh_cart_ui()
            self.action_tabs.visible = False
            self.food_name_text.value = f"✅ Saved Recipe: {name}!"
            if self.page: self.update()