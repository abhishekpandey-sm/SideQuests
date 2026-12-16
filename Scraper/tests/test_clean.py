
import unittest
from copy import deepcopy

from src.processing.clean import clean_places


class TestCleanPlaces(unittest.TestCase):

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

    def test_keeps_valid_place(self):
        result = clean_places([self.place])

        self.assertEqual(len(result), 1)

    def test_removes_invalid_place(self):
        invalid = deepcopy(self.place)
        invalid["name"] = ""

        result = clean_places([invalid])

        self.assertEqual(result, [])

    def test_removes_duplicate_osm_identity(self):
        duplicate = deepcopy(self.place)

        result = clean_places([
            self.place,
            duplicate
        ])

        self.assertEqual(len(result), 1)

    def test_keeps_different_osm_ids(self):
        second = deepcopy(self.place)
        second["osm_id"] = 456

        result = clean_places([
            self.place,
            second
        ])

        self.assertEqual(len(result), 2)

    def test_keeps_different_osm_types(self):
        second = deepcopy(self.place)
        second["osm_type"] = "way"

        result = clean_places([
            self.place,
            second
        ])

        self.assertEqual(len(result), 2)

    def test_keeps_same_name_with_different_osm_ids(self):
        second = deepcopy(self.place)
        second["osm_id"] = 456

        result = clean_places([
            self.place,
            second
        ])

        self.assertEqual(len(result), 2)

    def test_keeps_valid_places_and_discards_invalid_ones(self):
        invalid = deepcopy(self.place)
        invalid["latitude"] = 100

        result = clean_places([
            self.place,
            invalid
        ])

        self.assertEqual(len(result), 1)

    def test_does_not_mutate_input(self):
        original = deepcopy([self.place])

        clean_places([self.place])

        self.assertEqual([self.place], original)


if __name__ == "__main__":
    unittest.main()
