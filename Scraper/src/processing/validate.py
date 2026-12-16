import math

def validate_place(place: dict) -> bool:

    if not isinstance(place, dict):
        return False

    name = place.get("name")
    latitude = place.get("latitude")
    longitude = place.get("longitude")
    category = place.get("category")
    subcategory = place.get("subcategory")

    if not isinstance(name, str) or not name.strip():
        return False

    if  isinstance(latitude, bool) or not isinstance(latitude, (int, float)):
        return False

    if  isinstance(longitude, bool) or not isinstance(longitude, (int, float)):
        return False

    if not math.isfinite(latitude) or not math.isfinite(longitude):
        return False

    if not -90 <= latitude <= 90:
        return False

    if not -180 <= longitude <= 180:
        return False

    if not isinstance(category, str) or not category.strip():
        return False
    
    if not isinstance(subcategory, str) or not subcategory.strip():
        return False
    

    return True