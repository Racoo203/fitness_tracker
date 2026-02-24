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
        Extracts 100g fields and attempts to find the total package weight.
        """
        if not barcode:
            return None

        # Added 'product_quantity' and 'serving_quantity' to target fields
        target_fields = ["code", "product_name", "nutriments", "product_quantity", "serving_quantity"]
        
        try:
            response = self.api.product.get(barcode, fields=target_fields)

            if response and "code" in response:
                nutriments = response.get("nutriments", {})
                
                # --- Weight Extraction ---
                # Try to get the total package weight first (e.g., for Meal Deals)
                # Fallback to serving quantity if package weight is missing
                extracted_weight = None
                
                raw_weight = response.get("product_quantity") or response.get("serving_quantity")
                if raw_weight:
                    try:
                        # Convert to float (API usually returns numbers here, but string casts are safer)
                        extracted_weight = float(raw_weight)
                    except ValueError:
                        extracted_weight = None

                # Map OFF keys to our database model columns
                ingredient_data = {
                    "barcode": response.get("code"),
                    "name": response.get("product_name", "Unknown Product"),
                    "default_serving_grams": extracted_weight,
                    
                    # Macros
                    "energy_kcal": nutriments.get("energy-kcal_100g") or nutriments.get("energy_100g", 0.0),
                    "proteins_100g": nutriments.get("proteins_100g", 0.0),
                    "carbohydrates_100g": nutriments.get("carbohydrates_100g", 0.0),
                    "fat_100g": nutriments.get("fat_100g", 0.0),
                    
                    # Micros
                    "fiber_100g": nutriments.get("fiber_100g", 0.0),
                    "sodium_100g": nutriments.get("sodium_100g", 0.0),
                    "sugar_100g": nutriments.get("sugars_100g", 0.0)
                }
                
                return ingredient_data
            
            return None
            
        except Exception as e:
            print(f"API Error fetching {barcode}: {e}")
            return None