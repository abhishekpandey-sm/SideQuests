from processing.validate import validate_restaurant

def clean_restaurants(restaurants: list[dict]) -> list[dict]: 
    cleaned_restaurants = []
    seen_restaurants = set()

    for restaurant in restaurants:

        if not validate_restaurant(restaurant):
            continue

        osm_type = restaurant.get("osm_type")
        osm_id = restaurant.get("osm_id")

        if osm_type is not None and osm_id is not None:
            unique_id = (osm_type, osm_id)

            if unique_id in seen_restaurants:
                continue

            seen_restaurants.add(unique_id)

        cleaned_restaurants.append(restaurant)

    return cleaned_restaurants