
import unittest

from src.processing.validate import validate_place


class TestValidatePlace(unittest.TestCase):

    def setUp(self):
        self.place = {
            "osm_type": "node",
            "osm_id": 123,
            "name": "Test Restaurant",
            "categories": [
                {
                    "category": "food",
                    "subcategory": "restaurant"
                }
            ],
            "latitude": 28.70,
            "longitude": 77.13
        }

    def test_valid_place(self):
        self.assertTrue(validate_place(self.place))

    def test_rejects_non_dictionary(self):
        self.assertFalse(validate_place(None))
        self.assertFalse(validate_place("place"))

    def test_rejects_missing_name(self):
        place = self.place.copy()
        place["name"] = None

        self.assertFalse(validate_place(place))

    def test_rejects_empty_name(self):
        place = self.place.copy()
        place["name"] = "   "

        self.assertFalse(validate_place(place))

    def test_rejects_empty_categories(self):
        place = self.place.copy()
        place["categories"] = []

        self.assertFalse(validate_place(place))

    def test_rejects_non_list_categories(self):
        place = self.place.copy()
        place["categories"] = "food"

        self.assertFalse(validate_place(place))

    def test_rejects_invalid_classification(self):
        place = self.place.copy()
        place["categories"] = [
            {"category": "food"}
        ]

        self.assertFalse(validate_place(place))

    def test_rejects_non_dictionary_classification(self):
        place = self.place.copy()
        place["categories"] = ["food"]

        self.assertFalse(validate_place(place))

    def test_accepts_multiple_valid_categories(self):
        place = self.place.copy()
        place["categories"].append({
            "category": "entertainment",
            "subcategory": "gaming_arena"
        })

        self.assertTrue(validate_place(place))

    def test_rejects_invalid_latitude(self):
        for latitude in [-91, 91, "28.7", None, True]:
            with self.subTest(latitude=latitude):
                place = self.place.copy()
                place["latitude"] = latitude

                self.assertFalse(validate_place(place))

    def test_rejects_invalid_longitude(self):
        for longitude in [-181, 181, "77.13", None, True]:
            with self.subTest(longitude=longitude):
                place = self.place.copy()
                place["longitude"] = longitude

                self.assertFalse(validate_place(place))

    def test_rejects_nan_and_infinity(self):
        for coordinate in [float("nan"), float("inf"), float("-inf")]:
            with self.subTest(coordinate=coordinate):
                place = self.place.copy()
                place["latitude"] = coordinate

                self.assertFalse(validate_place(place))

    def test_accepts_coordinate_boundaries(self):
        place = self.place.copy()
        place["latitude"] = 90
        place["longitude"] = 180

        self.assertTrue(validate_place(place))


if __name__ == "__main__":
    unittest.main()
