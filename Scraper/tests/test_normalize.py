
import unittest

from src.processing.normalize import normalize_place


class TestNormalizePlace(unittest.TestCase):

    def setUp(self):
        self.element = {
            "type": "node",
            "id": 123,
            "lat": 28.70,
            "lon": 77.13,
            "timestamp": "2026-12-15T10:00:00Z",
            "tags": {
                "name": "Test Restaurant",
                "amenity": "restaurant",
                "cuisine": "indian",
                "phone": "1234567890",
                "website": "https://example.com",
                "opening_hours": "Mo-Su 10:00-22:00"
            }
        }

    def test_normalizes_basic_osm_element(self):
        result = normalize_place(
            self.element, "food", "restaurant"
        )

        self.assertEqual(result["osm_type"], "node")
        self.assertEqual(result["osm_id"], 123)
        self.assertEqual(result["name"], "Test Restaurant")
        self.assertEqual(result["latitude"], 28.70)
        self.assertEqual(result["longitude"], 77.13)

    def test_stores_app_classification(self):
        result = normalize_place(
            self.element, "food", "restaurant"
        )

        self.assertEqual(
            result["categories"],
            [{"category": "food", "subcategory": "restaurant"}]
        )

    def test_preserves_osm_tags_in_attributes(self):
        result = normalize_place(
            self.element, "food", "restaurant"
        )

        self.assertEqual(
            result["attributes"]["amenity"],
            "restaurant"
        )

        self.assertEqual(
            result["attributes"]["cuisine"],
            "indian"
        )

    def test_extracts_optional_fields(self):
        result = normalize_place(
            self.element, "food", "restaurant"
        )

        self.assertEqual(result["phone"], "1234567890")
        self.assertEqual(result["website"], "https://example.com")
        self.assertEqual(
            result["opening_hours"], "Mo-Su 10:00-22:00"
        )

    def test_uses_center_for_way_coordinates(self):
        element = {
            "type": "way",
            "id": 456,
            "center": {
                "lat": 28.71,
                "lon": 77.14
            },
            "tags": {"name": "Test Way"}
        }

        result = normalize_place(
            element, "food", "restaurant"
        )

        self.assertEqual(result["latitude"], 28.71)
        self.assertEqual(result["longitude"], 77.14)

    def test_missing_optional_fields_return_none(self):
        element = {
            "type": "node",
            "id": 789,
            "lat": 28.70,
            "lon": 77.13,
            "tags": {"name": "Simple Place"}
        }

        result = normalize_place(
            element, "food", "restaurant"
        )

        self.assertIsNone(result["phone"])
        self.assertIsNone(result["website"])
        self.assertIsNone(result["opening_hours"])

    def test_preserves_source_timestamp(self):
        result = normalize_place(
            self.element, "food", "restaurant"
        )

        self.assertEqual(
            result["source_updated_at"],
            "2026-12-15T10:00:00Z"
        )


if __name__ == "__main__":
    unittest.main()
