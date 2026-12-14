import json
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_FILE = DATA_DIR / "restaurants.json"


def load_resturants() -> list[dict]:
    if not DATA_FILE.exists():
        return []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        try:
            restaurants = json.load(file)
        except json.JSONDecodeError:
            return []

    if not isinstance(restaurants, list):
        raise ValueError("Expected restsaurants.json to contain a JSON list")

    return restaurants

def merge_restaurants( existing: list[dict], incoming: list[dict]) -> list[dict]:
    merged = [restaurant.copy() for restaurant in existing]

    existing_index = {}

    for index, restaurant in enumerate(merged):
        source_ids = restaurant.get("source_ids", {})
        osm = source_ids.get("openstreetmap", {})

        osm_type = osm.get("type")
        osm_id = osm.get("id")

        if osm_type is not None and osm_id is not None:
            existing_index[(osm_type, osm_id)] = index

    fetched_at = datetime.now(timezone.utc).isoformat()

    for restaurant in incoming:
        osm_type = restaurant.get("osm_type")
        osm_id = restaurant.get("osm_id")

        unique_id = None

        if osm_type is not None and osm_id is not None:
            unique_id = (osm_type, osm_id)

        if unique_id is not None and unique_id in existing_index:
            index = existing_index[unique_id]
            existing_restaurant = merged[index]

            for key, value in restaurant.items():
                if key not in ("osm_type", "osm_id", "source_updated_at"):
                    if value is not None:
                        existing_restaurant[key] = value

            source_metadata = existing_restaurant.setdefault("source_metadata", {})

            source_metadata["openstreetmap"] = {
                "updated_at": restaurant.get("source_updated_at"),
                "fetched_at": fetched_at 
            }

        else:
            new_restaurant = {
                key: value
                for key, value in restaurant.items()
                if key not in ("osm_type", "osm_id", "source_updated_at")
            }

            new_restaurant["restaurant_id"] = str(uuid4())

            new_restaurant["source_ids"] = {
                "openstreetmap": {
                    "type": osm_type,
                    "id": osm_id
                }
            }

            new_restaurant["source_metadata"] = {
                "openstreetmap": {
                    "updated_at": restaurant.get("source_updated_at"),
                    "fetched_at": fetched_at
                }
            }

            merged.append(new_restaurant)

            if unique_id is not None:
                existing_index[unique_id] = len(merged) - 1

    return merged

def save_restaurants(restaurants: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            restaurants,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Saved {len(restaurants)} restaurants.")
