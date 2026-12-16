from api.overpass import fetch_overpass_data
from processing.normalize import normalize_place
from processing.clean import clean_places
from storage.json_store import (load_places, merge_places, save_places)
from config.areas import AREAS
from config.categories import CATEGORIES



AREA_NAME = "hauz_khas"

category_config = CATEGORIES["restaurant"]

CATEGORY = category_config["category"]
SUBCATEGORY = category_config["subcategory"]

OSM_KEY = category_config["osm_key"]
OSM_VALUE = category_config["osm_value"]


def build_query(bbox: tuple, osm_key: str, osm_value: str) -> str:
    south, west, north, east = bbox

    return f"""
    [out:json][timeout:25];
    nwr["{OSM_KEY}"="{OSM_VALUE}"]({south},{west},{north},{east});
    out meta center;
    """

def main():
    area = AREAS.get(AREA_NAME)

    if area is None:
        raise ValueError(f"Unknown area: {AREA_NAME}")

    print(f"Collecting {SUBCATEGORY} data from {area['name']}")

    query = build_query(area["bbox"], OSM_KEY, OSM_VALUE)

    places = fetch_overpass_data(query)

    if places is None:
        print("Could not fetch place data.")
        return 

    elements = places.get("elements", [])

    normalized_places = [
        normalize_place(element, category=CATEGORY, subcategory=SUBCATEGORY)
        for element in elements
    ] 

    cleaned_places = clean_places(normalized_places)

    print("Raw Records: ", len(elements))
    print("Normalized Records: ", len(normalized_places))
    print("Cleaned Records: ", len(cleaned_places))

    existing_places = load_places()

    print("Previously Stored Records:", len(existing_places))

    updated_places = merge_places(
        existing_places,
        cleaned_places
    )

    save_places(updated_places)

    print("Total Stored Records:", len(updated_places))



if __name__ == "__main__":
    main()