from sqlalchemy.orm import Session
from sqlalchemy import or_

from models.ingredient import Ingredient
from models.recipe import Recipe, RecipeIngredient
from services.nutrition_service import NutritionService
from services.scanner_service import ScannerService

class DietController:
    """Orchestrates diet-related actions between Views, Services, and Models."""

    def __init__(self, db_session: Session, page=None):
        self.db = db_session
        self.page = page  # Flet page reference for showing snackbars/dialogs
        
        # Initialize Services
        self.nutrition_service = NutritionService()
        self.scanner_service = ScannerService()

        self.recipe_cart = []

    def handle_scan_button_click(self, e):
        """Triggered when the user clicks 'Scan Barcode' in the UI."""
        # 1. Open webcam and scan
        barcode = self.scanner_service.scan_barcode()
        
        if not barcode:
            self._show_message("Scan cancelled or failed.", error=True)
            return
            
        self._show_message(f"Barcode scanned: {barcode}. Fetching data...")
        
        # 2. Process the scanned barcode
        self.process_barcode(barcode)

    def process_barcode(self, barcode: str):
        """Checks the local DB first, then falls back to the API."""
        
        # 1. Check Local SQLite Database First (Saves API calls and time)
        existing_ingredient = self.db.query(Ingredient).filter(Ingredient.barcode == barcode).first()
        
        if existing_ingredient:
            self._show_message(f"Loaded from local DB: {existing_ingredient.name}")
            self._populate_ui_with_data(existing_ingredient)
            return

        # 2. Not in DB, fetch from OpenFoodFacts API
        api_data = self.nutrition_service.fetch_ingredient_by_barcode(barcode)
        
        if api_data:
            self._show_message(f"Found via API: {api_data['name']}. Saving to DB...")
            
            # Create a new SQLAlchemy model instance
            new_ingredient = Ingredient(**api_data)
            
            # Save to database so we never have to fetch it again
            self.db.add(new_ingredient)
            self.db.commit()
            self.db.refresh(new_ingredient)
            
            # Update UI
            self._populate_ui_with_data(new_ingredient)
            
            # Check for missing crucial data (e.g., energy is 0)
            if new_ingredient.energy_kcal == 0.0:
                self._prompt_manual_override(new_ingredient)
                
        else:
            self._show_message("Product not found in API. Please enter manually.", error=True)
            self._prompt_manual_override(Ingredient(barcode=barcode, name="Unknown Product"))

    def _populate_ui_with_data(self, ingredient: Ingredient):
        """Passes the fetched ingredient to the AddPage to enable logging."""
        print(f"\n✅ Found: {ingredient.name} ({ingredient.energy_kcal} kcal/100g)")
        
        # Check if the page has been linked
        if hasattr(self, 'add_page') and self.add_page:
            self.add_page.show_scanned_ingredient(ingredient)

    def _prompt_manual_override(self, ingredient: Ingredient):
        """Triggers the UI popup to let the user fill in missing nutritional data."""
        print(f"Triggering manual override for: {ingredient.name} (Barcode: {ingredient.barcode})")
        
        # <-- NEW: Automatically open the modal and pre-fill known data
        if hasattr(self, 'add_page') and self.add_page:
            # Pre-fill the barcode if they typed one
            self.add_page.manual_barcode.value = ingredient.barcode if ingredient.barcode else ""
            
            # If we know the name, pre-fill it. Otherwise leave it blank.
            if ingredient.name and ingredient.name != "Unknown Product":
                self.add_page.manual_name.value = ingredient.name
            else:
                self.add_page.manual_name.value = ""
                
            # Trigger the modal to open
            self.add_page.handle_manual_entry(None)

    def _show_message(self, message: str, error: bool = False):
        """Helper to show a snackbar notification in the Flet UI or print to console."""
        print(f"{'❌' if error else '✅'} {message}")
        # If running inside the Flet app, use SnackBar:
        # if self.page:
        #     import flet as ft
        #     color = ft.colors.RED_400 if error else ft.colors.GREEN_400
        #     self.page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=color)
        #     self.page.snack_bar.open = True
        #     self.page.update()

    def add_to_recipe_cart(self, ingredient: Ingredient, weight_grams: float):
        """Adds an ingredient and its batch weight to the temporary cart."""
        self.recipe_cart.append({
            "ingredient": ingredient,
            "weight_grams": weight_grams
        })
        self._show_message(f"Added {weight_grams}g of {ingredient.name} to recipe cart.")
        
    def get_cart_contents(self) -> list:
        """Returns the current items in the cart."""
        return self.recipe_cart

    def clear_cart(self):
        """Empties the cart without saving."""
        self.recipe_cart = []

    def save_recipe(self, recipe_name: str, total_servings: float) -> Recipe:
        """
        Takes all items in the cart, calculates the recipe relationships, 
        and saves them permanently to the database.
        """
        if not self.recipe_cart:
            self._show_message("Cannot save: Recipe cart is empty!", error=True)
            return None
        if not recipe_name:
            self._show_message("Cannot save: Recipe needs a name!", error=True)
            return None
        if total_servings <= 0:
            self._show_message("Total servings must be greater than 0!", error=True)
            return None

        # 1. Create the parent Recipe record
        new_recipe = Recipe(name=recipe_name, total_servings=total_servings)
        self.db.add(new_recipe)
        self.db.commit() # Commit now to generate the new_recipe.id
        self.db.refresh(new_recipe)

        # 2. Loop through the cart and create the Association records
        for item in self.recipe_cart:
            recipe_ingredient = RecipeIngredient(
                recipe_id=new_recipe.id,
                ingredient_id=item["ingredient"].id,
                weight_grams=item["weight_grams"]
            )
            self.db.add(recipe_ingredient)

        # 3. Final commit and cleanup
        self.db.commit()
        self.clear_cart()
        
        self._show_message(f"✅ Recipe '{recipe_name}' saved successfully!")
        return new_recipe
    
    def get_all_recipes(self) -> list:
        """Fetches all saved recipes from the database."""
        return self.db.query(Recipe).all()

    def delete_recipe(self, recipe_id: int):
        """Deletes a recipe and its associated ingredients."""
        recipe = self.db.query(Recipe).get(recipe_id)
        if recipe:
            self.db.delete(recipe)
            self.db.commit()
            self._show_message(f"Deleted recipe: {recipe.name}")

    def save_manual_ingredient(self, data: dict) -> Ingredient:
        """Saves a manually entered ingredient directly to the database."""
        
        # Create the new ingredient model
        new_ingredient = Ingredient(
            name=data.get("name", "Unknown Custom Food"),
            barcode=data.get("barcode") or None, # Nullable if no barcode exists
            energy_kcal=data.get("energy_kcal", 0.0),
            proteins_100g=data.get("proteins", 0.0),
            carbohydrates_100g=data.get("carbohydrates", 0.0),
            fat_100g=data.get("fat", 0.0),
            default_serving_grams=data.get("default_serving")
        )
        
        self.db.add(new_ingredient)
        self.db.commit()
        self.db.refresh(new_ingredient)
        
        self._show_message(f"✅ Saved custom food: {new_ingredient.name}")
        return new_ingredient
    
    def search_local_ingredients(self, search_term: str) -> list:
        """Searches the local database for ingredients matching the name or barcode."""
        if not search_term or len(search_term) < 2:
            return []
            
        search_pattern = f"%{search_term}%"
        
        # Search both name and barcode columns, limit to 10 results to keep UI clean
        results = self.db.query(Ingredient).filter(
            or_(
                Ingredient.name.ilike(search_pattern),
                Ingredient.barcode.ilike(search_pattern)
            )
        ).limit(10).all()
        
        return results