import requests as req

OVERPASS_URL = "https://ovp.dresel.systems/api-as/interpreter"

QUERY =  """
            [out:json][timeout:25];
            nwr["amenity"="restaurant"](28.69,77.11,28.71,77.15);
            out meta center;
        """



def fetch_restaurants(query: str):
    try: 
        response = req.post(OVERPASS_URL, data={"data": query}, headers={"User-Agent": "Scraper/1.0"}, timeout=60)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            print("Overpass API error:", data["error"])
            return None

        return data;

    except req.exceptions.Timeout:
        print("The request timed out")

    except req.exceptions.RequestException as e:
        print(f"An HTTP request error occurred; {e}")

    except ValueError as e:
        print(f"Could not parse the api response as JSON: , {e}")

    return None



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



def main():
    restaurants = fetch_restaurants(QUERY)

    if restaurants is None:
        print("Could not fetch resturant data")
        return 

    elements = restaurants.get("elements", [])

    normalized_restaurants = [
        normalize_restaurant(element)
        for element in elements
    ]

    print("Database timestamps: ", restaurants.get("osm3s", {}).get("timestamp_osm_base"))
    print("Total resturants: ", len(normalized_restaurants))

    if normalized_restaurants:
        print("First restaurant: ")
        print(normalized_restaurants[0])


if __name__ == "__main__":
    main()