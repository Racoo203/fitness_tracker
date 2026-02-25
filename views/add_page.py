import flet as ft

class AddPage(ft.Column):
    def __init__(self, diet_controller, log_controller):
        super().__init__()
        self.diet_controller = diet_controller
        self.log_controller = log_controller
        self.diet_controller.add_page = self
        
        self.expand = True
        self.current_ingredient = None
        self.active_mode = "log" # Can be "log" or "recipe"

        # --- 1. Shared Input Row (How to input data) ---
        self.search_input = ft.TextField(
            label="Search DB or Enter Barcode", 
            width=300, 
            on_change=self.handle_live_search,
            hint_text="e.g., 'Tuna' or '76109...'"
        )
        self.search_api_btn = ft.ElevatedButton("Search API", tooltip="Search OFF API by Barcode", on_click=self.handle_manual_search)
        self.scan_btn = ft.IconButton(icon=ft.icons.CAMERA_ALT, icon_size=30, tooltip="Scan Barcode", on_click=self.diet_controller.handle_scan_button_click)
        self.manual_btn = ft.TextButton("Manual Entry", icon=ft.icons.EDIT, on_click=self.handle_manual_entry)
        
        self.input_row = ft.Row([self.search_input, self.search_api_btn, self.scan_btn, self.manual_btn], alignment=ft.MainAxisAlignment.CENTER)

        # <-- NEW: A container to hold the live search results
        self.live_search_results = ft.Column(spacing=2, visible=False)

        # --- Shared Result Display ---
        self.food_name_text = ft.Text("", size=20, weight=ft.FontWeight.BOLD)
        self.food_macro_text = ft.Text("", size=14, color=ft.colors.GREY_400)
        self.result_display = ft.Column([self.food_name_text, self.food_macro_text], horizontal_alignment=ft.CrossAxisAlignment.CENTER, visible=False)

        # --- Shared Result Display ---
        self.food_name_text = ft.Text("", size=20, weight=ft.FontWeight.BOLD)
        self.food_macro_text = ft.Text("", size=14, color=ft.colors.GREY_400)
        self.result_display = ft.Column([self.food_name_text, self.food_macro_text], horizontal_alignment=ft.CrossAxisAlignment.CENTER, visible=False)

        # --- 2. Tab 1: Log Ingredient ---
        self.log_weight_input = ft.TextField(label="Amount Eaten (grams/ml)", width=200, keyboard_type=ft.KeyboardType.NUMBER)
        self.log_btn = ft.ElevatedButton("Log to Diary", icon=ft.icons.ADD_TASK, on_click=self.handle_log_click, bgcolor=ft.colors.GREEN_600, color=ft.colors.WHITE)
        self.log_action_area = ft.Column([
                self.log_weight_input, 
                self.log_btn
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, 
            visible=False
        )
        
        self.tab_log = ft.Tab(
            text="Log Ingredient",
            content=ft.Column([
                ft.Divider(height=20), 
                self.input_row, 
                self.live_search_results,
                self.result_display, 
                self.log_action_area
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        )

        # --- 3. Tab 2: Recipe Builder ---
        self.recipe_weight_input = ft.TextField(label="Batch Amount (grams)", width=200, keyboard_type=ft.KeyboardType.NUMBER)
        self.add_to_cart_btn = ft.ElevatedButton("Add to Cart", icon=ft.icons.ADD_SHOPPING_CART, on_click=self.handle_add_to_cart)
        self.recipe_action_area = ft.Row([self.recipe_weight_input, self.add_to_cart_btn], alignment=ft.MainAxisAlignment.CENTER, visible=False)
        
        self.cart_list_ui = ft.Column()
        self.recipe_name_input = ft.TextField(label="Recipe Name", expand=True)
        self.recipe_servings_input = ft.TextField(label="Total Meals Yielded", width=150, keyboard_type=ft.KeyboardType.NUMBER, value="1")
        self.save_recipe_btn = ft.ElevatedButton("Save Recipe", on_click=self.handle_save_recipe, bgcolor=ft.colors.ORANGE_600, color=ft.colors.WHITE)
        self.cancel_edit_btn = ft.TextButton("Cancel Edit", on_click=self.handle_cancel_edit, visible=False, icon=ft.icons.CANCEL)

        self.tab_recipe = ft.Tab(
            text="Recipe Builder",
            content=ft.Column([
                ft.Divider(height=20), self.input_row, self.live_search_results, self.result_display, self.recipe_action_area,
                ft.Divider(), ft.Text("Cart:", weight=ft.FontWeight.BOLD), self.cart_list_ui,
                ft.Row([self.recipe_name_input, self.recipe_servings_input]), 
                ft.Row([self.save_recipe_btn, self.cancel_edit_btn], alignment=ft.MainAxisAlignment.CENTER) # <-- ADDED CANCEL BTN
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, scroll=ft.ScrollMode.AUTO)
        )

        # --- 4. Tab 3: My Recipes (Log & Manage) ---
        self.saved_recipes_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        self.tab_my_recipes = ft.Tab(text="My Recipes", content=ft.Container(content=self.saved_recipes_list, padding=20))

        # --- 5. Manual Entry Modal UI ---
        self.manual_name = ft.TextField(label="Food Name *", width=300)
        self.manual_barcode = ft.TextField(label="Barcode (Optional)", width=300)
        self.manual_kcal = ft.TextField(label="Calories (kcal/100g)", width=140, keyboard_type=ft.KeyboardType.NUMBER)
        self.manual_protein = ft.TextField(label="Protein (g/100g)", width=140, keyboard_type=ft.KeyboardType.NUMBER)
        self.manual_carbs = ft.TextField(label="Carbs (g/100g)", width=140, keyboard_type=ft.KeyboardType.NUMBER)
        self.manual_fat = ft.TextField(label="Fat (g/100g)", width=140, keyboard_type=ft.KeyboardType.NUMBER)
        self.manual_serving = ft.TextField(label="Default Serving (g/ml) (Optional)", width=300, keyboard_type=ft.KeyboardType.NUMBER)

        self.manual_modal = ft.AlertDialog(
            title=ft.Text("Add Custom Food"),
            content=ft.Column([
                self.manual_name,
                self.manual_barcode,
                ft.Row([self.manual_kcal, self.manual_protein]),
                ft.Row([self.manual_carbs, self.manual_fat]),
                self.manual_serving
            ], tight=True), # 'tight=True' keeps the modal from expanding unnecessarily
            actions=[
                ft.TextButton("Cancel", on_click=self.close_manual_modal),
                ft.ElevatedButton("Save Food", on_click=self.submit_manual_entry, bgcolor=ft.colors.BLUE_600, color=ft.colors.WHITE)
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        
        # --- Main Layout ---
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[self.tab_log, self.tab_recipe, self.tab_my_recipes],
            expand=1,
            on_change=self.handle_tab_change
        )
        self.controls = [ft.Text("Add Food & Recipes", size=28, weight=ft.FontWeight.BOLD), self.tabs]

    # --- Interaction Logic ---
    
    def handle_tab_change(self, e):
        """Sets the active mode and refreshes the recipe list if needed."""
        idx = e.control.selected_index
        self.active_mode = "log" if idx == 0 else "recipe"
        self.reset_inputs()
        if idx == 2:
            self.refresh_saved_recipes_ui()

    def handle_manual_search(self, e):
        """Triggers barcode search from the text field."""
        barcode = self.search_input.value.strip() # Changed from barcode_input
        if barcode:
            self.diet_controller.process_barcode(barcode)
            self.search_input.value = ""
            self.live_search_results.visible = False

    def handle_manual_entry(self, e):
        """Opens the Manual Entry pop-up modal."""
        self.page.dialog = self.manual_modal
        self.manual_modal.open = True
        self.page.update()

    def close_manual_modal(self, e):
        """Closes the modal without saving."""
        self.manual_modal.open = False
        self.page.update()

    def submit_manual_entry(self, e):
        """Extracts data from the modal, saves it via controller, and updates the UI."""
        if not self.manual_name.value.strip():
            # In a full app you might show a snackbar here to warn them
            print("❌ Food name is required!")
            return

        # Helper function to safely parse text inputs into floats
        def safe_float(val):
            try: return float(val)
            except ValueError: return 0.0

            # Package the data
        data = {
            "name": self.manual_name.value.strip(),
            "barcode": self.manual_barcode.value.strip(),
            "energy_kcal": safe_float(self.manual_kcal.value),
            "proteins": safe_float(self.manual_protein.value),
            "carbohydrates": safe_float(self.manual_carbs.value),
            "fat": safe_float(self.manual_fat.value),
            "default_serving": safe_float(self.manual_serving.value) if self.manual_serving.value.strip() else None
        }

        # Save to database
        new_ingredient = self.diet_controller.save_manual_ingredient(data)

        # Clean up the modal for the next time it gets opened
        self.manual_name.value = ""
        self.manual_barcode.value = ""
        self.manual_kcal.value = ""
        self.manual_protein.value = ""
        self.manual_carbs.value = ""
        self.manual_fat.value = ""
        self.manual_serving.value = ""
        
        self.manual_modal.open = False
        self.page.update()

        # Seamless transition: Act as if they just scanned this new food!
        self.show_scanned_ingredient(new_ingredient)

    def show_scanned_ingredient(self, ingredient):
        """Displays the fetched ingredient in the active tab."""
        self.current_ingredient = ingredient
        self.food_name_text.value = ingredient.name
        self.food_macro_text.value = f"{ingredient.energy_kcal} kcal | P: {ingredient.proteins_100g}g | C: {ingredient.carbohydrates_100g}g | F: {ingredient.fat_100g}g"
        self.result_display.visible = True
        
        # Pre-fill weights if the API provided them
        default_weight = str(ingredient.default_serving_grams) if ingredient.default_serving_grams else ""
        self.log_weight_input.value = default_weight
        self.recipe_weight_input.value = default_weight

        # Show the correct action area based on the active tab
        if self.active_mode == "log":
            self.log_action_area.visible = True
            self.recipe_action_area.visible = False
        else:
            self.log_action_area.visible = False
            self.recipe_action_area.visible = True

        if self.page: self.update()

    def handle_log_click(self, e):
        if not self.current_ingredient: return
        try: weight = float(self.log_weight_input.value)
        except ValueError: return
            
        self.log_controller.log_ingredient(self.current_ingredient, weight)
        self.reset_inputs()
        self.food_name_text.value = f"✅ Logged {weight}g successfully!"
        if self.page: self.update()

    def handle_add_to_cart(self, e):
        if not self.current_ingredient: return
        try: weight = float(self.recipe_weight_input.value)
        except ValueError: return
            
        self.diet_controller.add_to_recipe_cart(self.current_ingredient, weight)
        self.refresh_cart_ui()
        self.reset_inputs()
        self.food_name_text.value = "Scan next ingredient..."
        if self.page: self.update()

    def refresh_cart_ui(self):
        """Rebuilds cart UI with inline delete buttons."""
        self.cart_list_ui.controls.clear()
        for i, item in enumerate(self.diet_controller.get_cart_contents()):
            # Use lambda to pass the specific index (i) of the item to be removed
            del_btn = ft.IconButton(
                icon=ft.icons.CLOSE, icon_color=ft.colors.RED_400, icon_size=16,
                on_click=lambda e, idx=i: self.handle_remove_cart_item(idx)
            )
            row = ft.Row([
                ft.Text(f"• {item['weight_grams']}g of {item['ingredient'].name}", size=14),
                del_btn
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, width=300)
            
            self.cart_list_ui.controls.append(row)
        
        if self.page: self.update()

    def handle_remove_cart_item(self, index):
        self.diet_controller.remove_from_cart(index)
        self.refresh_cart_ui()

    def handle_save_recipe(self, e):
        name = self.recipe_name_input.value
        try: servings = float(self.recipe_servings_input.value)
        except ValueError: servings = 1.0
            
        if self.diet_controller.save_recipe(name, servings):
            self.recipe_name_input.value = ""
            self.recipe_servings_input.value = "1"
            self.save_recipe_btn.text = "Save Recipe"  # <-- Reset button text
            self.cancel_edit_btn.visible = False
            self.refresh_cart_ui()
            self.reset_inputs()
            self.food_name_text.value = f"✅ Saved Recipe!"
            if self.page: self.update()

    def reset_inputs(self):
        """Hides results and clears fields for the next action."""
        self.current_ingredient = None
        self.search_input.value = "" # <--- FIXED: Changed from barcode_input
        self.result_display.visible = False
        self.log_action_area.visible = False
        self.recipe_action_area.visible = False
        self.live_search_results.visible = False # <--- Ensure search dropdown hides
        if self.page: self.update()

    # --- Tab 3 Logic (Manage Recipes) ---
    def refresh_saved_recipes_ui(self):
        """Populates the 'My Recipes' tab."""
        self.saved_recipes_list.controls.clear()
        recipes = self.diet_controller.get_all_recipes()
        
        if not recipes:
            self.saved_recipes_list.controls.append(ft.Text("No recipes saved yet.", color=ft.colors.GREY_500))
            if self.page: self.update()
            return

        for recipe in recipes:
            log_btn = ft.ElevatedButton("Log 1 Serving", icon=ft.icons.ADD, bgcolor=ft.colors.GREEN_600, color=ft.colors.WHITE, on_click=lambda e, r=recipe: self.handle_log_recipe(r))
            edit_btn = ft.IconButton(icon=ft.icons.EDIT, icon_color=ft.colors.BLUE_400, tooltip="Edit", on_click=lambda e, r=recipe: self.handle_edit_recipe(r))
            del_btn = ft.IconButton(icon=ft.icons.DELETE, icon_color=ft.colors.RED_400, tooltip="Delete Recipe", on_click=lambda e, r_id=recipe.id: self.handle_delete_recipe(r_id))
            
            row = ft.Container(
                content=ft.Row([
                    ft.Column([ft.Text(recipe.name, weight=ft.FontWeight.BOLD), ft.Text(f"Yields: {recipe.total_servings} servings", size=12, color=ft.colors.GREY_400)], expand=True),
                    log_btn, edit_btn, del_btn
                ]), padding=10, bgcolor=ft.colors.SURFACE_VARIANT, border_radius=8
            )
            self.saved_recipes_list.controls.append(row)
            
        if self.page: self.update()

    def handle_log_recipe(self, recipe):
        """Logs exactly 1 serving of the selected recipe."""
        self.log_controller.log_recipe(recipe, servings_eaten=1.0)
        self._show_temp_message(f"✅ Logged 1 serving of {recipe.name}!")

    def handle_delete_recipe(self, recipe_id):
        self.diet_controller.delete_recipe(recipe_id)
        self.refresh_saved_recipes_ui()

    def _show_temp_message(self, message):
        """A quick helper to show a message at the top of the recipes list."""
        self.saved_recipes_list.controls.insert(0, ft.Text(message, color=ft.colors.GREEN_400, weight=ft.FontWeight.BOLD))
        if self.page: self.update()

    def handle_live_search(self, e):
        """Fires every time the user types in the search box."""
        query = self.search_input.value.strip()
        
        # Clear results if query is too short
        if len(query) < 2:
            self.live_search_results.controls.clear()
            self.live_search_results.visible = False
            self.page.update()
            return

        # Fetch matches from the local database
        results = self.diet_controller.search_local_ingredients(query)
        self.live_search_results.controls.clear()

        if results:
            for ing in results:
                # Add a clickable tile for each matching ingredient
                tile = ft.Container(
                    content=ft.Text(f"{ing.name} ({ing.energy_kcal} kcal)"),
                    padding=10,
                    bgcolor=ft.colors.SURFACE_VARIANT,
                    border_radius=5,
                    width=400,
                    on_click=lambda e, selected_ing=ing: self.handle_search_result_click(selected_ing),
                    ink=True # Adds a nice ripple effect when clicked
                )
                self.live_search_results.controls.append(tile)
            self.live_search_results.visible = True
        else:
            self.live_search_results.visible = False
            
        self.page.update()

    def handle_search_result_click(self, ingredient):
        """Handles what happens when a user clicks an item from the search results."""
        # Clear and hide the search list
        self.search_input.value = ""
        self.live_search_results.controls.clear()
        self.live_search_results.visible = False
        
        # Act exactly as if the user just scanned this item with the camera
        self.show_scanned_ingredient(ingredient)

    def handle_edit_recipe(self, recipe):
        """Loads a recipe into the cart and forces the UI to switch to the Builder tab."""
        self.diet_controller.load_recipe_for_editing(recipe.id)
        
        # Pre-fill the text boxes
        self.recipe_name_input.value = recipe.name
        self.recipe_servings_input.value = str(recipe.total_servings)
        self.save_recipe_btn.text = "Update Recipe"
        self.cancel_edit_btn.visible = True
        
        # Switch tab context
        self.tabs.selected_index = 1 
        self.active_mode = "recipe"
        self.refresh_cart_ui()
        
    def handle_cancel_edit(self, e):
        """Aborts edit and resets the Builder tab."""
        self.diet_controller.cancel_edit()
        self.recipe_name_input.value = ""
        self.recipe_servings_input.value = "1"
        self.save_recipe_btn.text = "Save Recipe"
        self.cancel_edit_btn.visible = False
        self.refresh_cart_ui()