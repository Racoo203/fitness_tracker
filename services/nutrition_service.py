from typing import Optional, Dict, Any
from openfoodfacts import API, Country

class NutritionService:
    """Service layer to handle OpenFoodFacts API interactions."""
    
    def __init__(self, user_agent: str = "PersonalNutritionTracker/1.0 (rcorreao203@gmail.com)"):
        # Initialize the API client once when the app starts
        self.api = API(
            user_agent=user_agent,
            country=Country.uk
        )

    def fetch_ingredient_by_barcode(self, barcode: str) -> Optional[Dict[str, Any]]:
        """
        Fetches nutritional data for a single barcode deterministically.
        Extracts 100g fields and formats them for the SQLAlchemy Model.
        """
        if not barcode:
            return None

        target_fields = ["code", "product_name", "nutriments", "serving_size"]
        
        try:
            # Fetch single product
            response = self.api.product.get(barcode, fields=target_fields)

            if response and "code" in response:
                nutriments = response.get("nutriments", {})
                
                # Map OpenFoodFacts keys to our database model columns
                # We use .get() so missing fields return None rather than crashing
                ingredient_data = {
                    "barcode": response.get("code"),
                    "name": response.get("product_name", "Unknown Product"),
                    
                    # Macros
                    # OFF sometimes uses 'energy-kcal' or 'energy'
                    "energy_kcal": nutriments.get("energy-kcal_100g") or nutriments.get("energy_100g", 0.0),
                    "proteins_100g": nutriments.get("proteins_100g", 0.0),
                    "carbohydrates_100g": nutriments.get("carbohydrates_100g", 0.0),
                    "fat_100g": nutriments.get("fat_100g", 0.0),
                    
                    # Micros
                    "fiber_100g": nutriments.get("fiber_100g", 0.0),
                    "sodium_100g": nutriments.get("sodium_100g", 0.0),
                    "sugar_100g": nutriments.get("sugars_100g", 0.0) # OFF uses 'sugars'
                }
                
                return ingredient_data
            
            # Barcode not found in OFF database
            return None
            
        except Exception as e:
            # Fails gracefully to prevent app crashes (e.g., if offline)
            print(f"API Error fetching {barcode}: {e}")
            return None