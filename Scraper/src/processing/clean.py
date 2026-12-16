from processing.validate import validate_place

def clean_places(places: list[dict]) -> list[dict]: 
    cleaned_places = []
    seen_places = set()

    for place in places:

        if not validate_place(place):
            continue

        osm_type = place.get("osm_type")
        osm_id = place.get("osm_id")

        if osm_type is not None and osm_id is not None:
            unique_id = (osm_type, osm_id)

            if unique_id in seen_places:
                continue

            seen_places.add(unique_id)

        cleaned_places.append(place)

    return cleaned_places