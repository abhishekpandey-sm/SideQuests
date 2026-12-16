def normalize_place(element: dict, category: str, subcategory: str) -> dict:

    tags = element.get("tags", {})
    coordinates = element.get("center", element)

    return {
        "osm_type": element.get("type"),
        "osm_id": element.get("id"),
        "name": tags.get("name"),

        "categories": [{
            "category": category,
            "subcategory": subcategory,
        }],

        "latitude": coordinates.get("lat"),
        "longitude": coordinates.get("lon"),

        "phone": tags.get("phone"),
        "website": tags.get("website"),
        "opening_hours": tags.get("opening_hours"),

        "attributes": {
            key: value
            for key, value in tags.items()
            if key not in {
                "name",
                "phone",
                "website",
                "opening_hours"
            }
        },

        "source_updated_at": element.get("timestamp")
    }


