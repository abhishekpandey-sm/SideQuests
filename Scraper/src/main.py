from api.overpass import fetch_overpass_data
from processing.normalize import normalize_restaurant
from processing.clean import clean_restaurants
from storage.json_store import (load_resturants ,merge_restaurants, save_restaurants)

QUERY =  """
            [out:json][timeout:25];
            nwr["amenity"="restaurant"](25.69,73.11,28.71,77.15);
            out meta center;
        """

def main():
    restaurants = fetch_overpass_data(QUERY)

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