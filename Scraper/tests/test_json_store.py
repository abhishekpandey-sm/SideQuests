
import unittest
from copy import deepcopy

from src.storage.json_store import merge_places


class TestMergePlaces(unittest.TestCase):

    def setUp(self):
        self.existing = [
            {
                "place_id": "place-001",
                "name": "Test Restaurant",
                "categories": [
                    {
                        "category": "food",
                        "subcategory": "restaurant"
                    }
                ],
                "latitude": 28.70,
                "longitude": 77.13,
                "phone": "1234567890",
                "source_ids": {
                    "openstreetmap": {
                        "type": "node",
                        "id": 123
                    }
                },
                "source_metadata": {
                    "openstreetmap": {
                        "updated_at": "2026-12-15T10:00:00Z",
                        "fetched_at": "2026-12-15T10:05:00Z"
                    }
                }
            }
        ]

        self.incoming = [
            {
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
                "longitude": 77.13,
                "source_updated_at": "2026-12-16T10:00:00Z"
            }
        ]

    # 1. Repeated collection must not create duplicates.
    def test_repeated_collection_does_not_create_duplicates(self):
        merged = merge_places(self.existing, self.incoming)

        self.assertEqual(len(merged), 1)

    # 2. Existing place_id must be preserved.
    def test_existing_place_id_is_preserved(self):
        merged = merge_places(self.existing, self.incoming)

        self.assertEqual(
            merged[0]["place_id"],
            "place-001"
        )

    # 3. Duplicate classifications must not be added.
    def test_duplicate_category_is_not_added(self):
        merged = merge_places(self.existing, self.incoming)

        self.assertEqual(len(merged[0]["categories"]), 1)

    # 4. New categories must be merged into existing places.
    def test_cross_category_merging(self):
        incoming = deepcopy(self.incoming)

        incoming[0]["categories"] = [
            {
                "category": "entertainment",
                "subcategory": "gaming_arena"
            }
        ]

        merged = merge_places(self.existing, incoming)

        self.assertEqual(len(merged), 1)
        self.assertEqual(len(merged[0]["categories"]), 2)

        self.assertIn(
            {
                "category": "food",
                "subcategory": "restaurant"
            },
            merged[0]["categories"]
        )

        self.assertIn(
            {
                "category": "entertainment",
                "subcategory": "gaming_arena"
            },
            merged[0]["categories"]
        )

    # 5. Incoming coordinates must update the existing place.
    def test_incoming_coordinates_are_merged(self):
        incoming = deepcopy(self.incoming)

        incoming[0]["latitude"] = 28.71
        incoming[0]["longitude"] = 77.14

        merged = merge_places(self.existing, incoming)

        self.assertEqual(merged[0]["latitude"], 28.71)
        self.assertEqual(merged[0]["longitude"], 77.14)

    # 6. Incoming None must not overwrite existing values.
    def test_none_values_do_not_overwrite_existing_data(self):
        incoming = deepcopy(self.incoming)

        incoming[0]["phone"] = None

        merged = merge_places(self.existing, incoming)

        self.assertEqual(
            merged[0]["phone"],
            "1234567890"
        )

    # 7. Existing source identity must be preserved.
    def test_source_ids_are_preserved(self):
        merged = merge_places(self.existing, self.incoming)

        self.assertEqual(
            merged[0]["source_ids"]["openstreetmap"]["type"],
            "node"
        )

        self.assertEqual(
            merged[0]["source_ids"]["openstreetmap"]["id"],
            123
        )

    # 8. Source metadata must be updated.
    def test_source_metadata_is_updated(self):
        merged = merge_places(self.existing, self.incoming)

        metadata = merged[0]["source_metadata"]["openstreetmap"]

        self.assertEqual(
            metadata["updated_at"],
            "2026-12-16T10:00:00Z"
        )

        self.assertIsNotNone(metadata["fetched_at"])

    # 9. Original existing records must not be mutated.
    def test_existing_input_is_not_mutated(self):
        original = deepcopy(self.existing)

        merge_places(self.existing, self.incoming)

        self.assertEqual(self.existing, original)

    # 10. Original incoming records must not be mutated.
    def test_incoming_input_is_not_mutated(self):
        original = deepcopy(self.incoming)

        merge_places(self.existing, self.incoming)

        self.assertEqual(self.incoming, original)

    # 11. Different OSM types with the same ID are different places.
    def test_different_osm_types_are_not_merged(self):
        incoming = [
            {
                "osm_type": "way",
                "osm_id": 123,
                "name": "Another Place",
                "categories": [
                    {
                        "category": "food",
                        "subcategory": "restaurant"
                    }
                ]
            }
        ]

        merged = merge_places(self.existing, incoming)

        self.assertEqual(len(merged), 2)

        self.assertEqual(
            merged[0]["source_ids"]["openstreetmap"]["type"],
            "node"
        )

        self.assertEqual(
            merged[1]["source_ids"]["openstreetmap"]["type"],
            "way"
        )

    # 12. New places must receive unique place IDs.
    def test_new_place_gets_place_id(self):
        incoming = [
            {
                "osm_type": "node",
                "osm_id": 456,
                "name": "New Restaurant",
                "categories": [
                    {
                        "category": "food",
                        "subcategory": "restaurant"
                    }
                ]
            }
        ]

        merged = merge_places([], incoming)

        self.assertEqual(len(merged), 1)
        self.assertIsInstance(merged[0]["place_id"], str)
        self.assertTrue(merged[0]["place_id"])

    # 13. Multiple new records must be added.
    def test_multiple_new_places_are_added(self):
        incoming = [
            {
                "osm_type": "node",
                "osm_id": 456,
                "name": "Restaurant A",
                "categories": []
            },
            {
                "osm_type": "way",
                "osm_id": 789,
                "name": "Restaurant B",
                "categories": []
            }
        ]

        merged = merge_places([], incoming)

        self.assertEqual(len(merged), 2)

        self.assertNotEqual(
            merged[0]["place_id"],
            merged[1]["place_id"]
        )

    # 14. Incoming records without OSM identity are not deduplicated.
    def test_missing_osm_identity_creates_separate_records(self):
        incoming = [
            {
                "name": "Unknown Place",
                "categories": []
            },
            {
                "name": "Unknown Place",
                "categories": []
            }
        ]

        merged = merge_places([], incoming)

        self.assertEqual(len(merged), 2)


if __name__ == "__main__":
    unittest.main()
