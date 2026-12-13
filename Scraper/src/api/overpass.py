import requests as req

OVERPASS_URL = "https://ovp.dresel.systems/api-as/interpreter"

def fetch_overpass_data(query: str):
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