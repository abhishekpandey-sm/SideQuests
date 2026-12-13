def normalize_restaurant(element: dict):

    tags = element.get("tags", {})
    coordinates = element.get("center", element)

    return {
        "osm_type": element.get("type"),
        "osm_id": element.get("id"),
        "name": tags.get("name"),
        "cuisine": tags.get("cuisine"),
        "latitude": coordinates.get("lat"),
        "longitude": coordinates.get("lon"),
        "phone": tags.get("phone"),
        "website": tags.get("website"),
        "opening_hours": tags.get("opening_hours"),
        "source_updated_at": element.get("timestamp")
    }


