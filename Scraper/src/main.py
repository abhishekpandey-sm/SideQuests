from api.overpass import fetch_overpass_data
from processing.normalize import normalize_restaurant
from processing.clean import clean_restaurants
from storage.json_store import (load_resturants ,merge_restaurants, save_restaurants)
from config.areas import AREAS

AREA_NAME = "pitampura"


def build_query(bbox: tuple) -> str:
    south, west, north, east = bbox

    return f"""
    [out:json][timeout:25];
    nwr["amenity"="restaurant"]({south},{west},{north},{east});
    out meta center;
    """

def main():
    area = AREAS.get(AREA_NAME)

    if area is None:
        raise ValueError(f"Unknown area: {AREA_NAME}")

    print(f"Collecting restaurants from: {area['name']}")

    query = build_query(area["bbox"])

    restaurants = fetch_overpass_data(query)

    if restaurants is None:
        print("Could not fetch resturant data")
        return 

    elements = restaurants.get("elements", [])

    normalized_restaurants = [
        normalize_restaurant(element)
        for element in elements
    ] 

    cleaned_restaurants = clean_restaurants(normalized_restaurants)

    print("Raw Records: ", len(elements))
    print("Normalized Records: ", len(normalized_restaurants))
    print("Cleaned Records: ", len(cleaned_restaurants))

    existing_restaurants = load_resturants()

    print("Previously Stored Records:", len(existing_restaurants))

    updated_restaurants = merge_restaurants(
        existing_restaurants,
        cleaned_restaurants
    )

    save_restaurants(updated_restaurants)

    print("Total Stored Records:", len(updated_restaurants))



if __name__ == "__main__":
    main()