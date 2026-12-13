import math

def validate_restaurant(restaurant: dict) -> bool:
    name = restaurant.get("name")
    latitude = restaurant.get("latitude")
    longitude = restaurant.get("longitude")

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

    return True