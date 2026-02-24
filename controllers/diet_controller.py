from sqlalchemy.orm import Session
from models.ingredient import Ingredient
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
        """Triggers a UI popup to let the user fill in missing nutritional data."""
        print(f"Triggering manual override for: {ingredient.name} (Barcode: {ingredient.barcode})")
        # In Flet, you would open an AlertDialog here with TextFields for the user to fill out.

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