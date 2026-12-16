import json
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from copy import deepcopy

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_FILE = DATA_DIR / "places.json"


def load_places() -> list[dict]:
    if not DATA_FILE.exists():
        return []

    if DATA_FILE.stat().st_size == 0:
        return []
    
    with DATA_FILE.open("r", encoding="utf-8") as file:
        try:
            places = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError("places.json contains invalid JSON") from error

    if not isinstance(places, list):
        raise ValueError("Expected places.json to contain a JSON list")

    return places

def merge_categories( existing: list[dict], incoming: list[dict]) -> list[dict]:
    merged = deepcopy(existing)

    for classification in incoming:
        if classification not in merged:
            merged.append(deepcopy(classification))

    return merged
    

def merge_places( existing: list[dict], incoming: list[dict]) -> list[dict]:
    merged = deepcopy(existing)

    existing_index = {}

    for index, place in enumerate(merged):
        source_ids = place.get("source_ids", {})
        osm = source_ids.get("openstreetmap", {})

        osm_type = osm.get("type")
        osm_id = osm.get("id")

        if osm_type is not None and osm_id is not None:
            existing_index[(osm_type, osm_id)] = index

    fetched_at = datetime.now(timezone.utc).isoformat()

    for place in incoming:
        osm_type = place.get("osm_type")
        osm_id = place.get("osm_id")

        unique_id = None

        if osm_type is not None and osm_id is not None:
            unique_id = (osm_type, osm_id)

        if unique_id is not None and unique_id in existing_index:
            index = existing_index[unique_id]
            existing_place = merged[index]

            for key, value in place.items():
                if key in ("osm_type", "osm_id", "source_updated_at"):
                    continue

                if key == "categories":
                    existing_place["categories"] = merge_categories(
                        existing_place.get("categories", []),
                        value or []
                    )
                    continue

                if key in ("place_id", "source_ids", "source_metadata"):
                    continue

                if value is not None:
                    existing_place[key] = value                

            source_metadata = existing_place.setdefault("source_metadata", {})
            osm_metadata = source_metadata.setdefault("openstreetmap", {})

            osm_metadata["updated_at"] = place.get("source_updated_at")
            osm_metadata["fetched_at"] = fetched_at

        else:
            new_place = {
                key: value
                for key, value in place.items()
                if key not in ("osm_type", "osm_id", "source_updated_at")
            }

            new_place["place_id"] = str(uuid4())

            new_place["source_ids"] = {
                "openstreetmap": {
                    "type": osm_type,
                    "id": osm_id
                }
            }

            new_place["source_metadata"] = {
                "openstreetmap": {
                    "updated_at": place.get("source_updated_at"),
                    "fetched_at": fetched_at
                }
            }

            merged.append(new_place)

            if unique_id is not None:
                existing_index[unique_id] = len(merged) - 1

    return merged

def save_places(places: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            places,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Saved {len(places)} places.")
