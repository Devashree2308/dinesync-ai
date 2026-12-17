import unittest
import pandas as pd

from recommender import validate_recommendations


class RecommendationValidationTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame([
            {
                "name": "Quiet Veg Cafe",
                "area": "FC Road",
                "cuisine": "Cafe",
                "price_per_person": 450,
                "vegetarian_options": "fully vegetarian",
                "noise_level": "quiet",
                "good_for": "coffee|talk",
                "website_or_maps": "https://example.com",
                "image_url": "",
                "notes": "Sample test row",
            },
            {
                "name": "Limited Menu Bistro",
                "area": "Koregaon Park",
                "cuisine": "Bistro",
                "price_per_person": 700,
                "vegetarian_options": "limited",
                "noise_level": "lively",
                "good_for": "groups",
                "website_or_maps": "",
                "image_url": "",
                "notes": "",
            },
        ])
        self.profiles = [
            {
                "name": "Person 1",
                "budget": 500,
                "diet": "Vegetarian required",
                "mood": "Quiet",
                "priority": "Good for conversation",
            }
        ]

    def test_accepts_known_vegetarian_restaurant_and_uses_csv_price(self):
        model_result = {
            "overall_note": "A quiet option.",
            "recommendations": [{
                "restaurant_name": "Quiet Veg Cafe",
                "rank": 1,
                "summary": "A suitable cafe.",
                "reasons": ["Fully vegetarian"],
                "tradeoffs": [],
            }],
        }
        picks, note, warnings = validate_recommendations(
            self.df, model_result, self.profiles
        )
        self.assertEqual(picks[0]["name"], "Quiet Veg Cafe")
        self.assertEqual(picks[0]["price"], 450)
        self.assertEqual(picks[0]["area"], "FC Road")
        self.assertEqual(note, "A quiet option.")
        self.assertEqual(warnings, [])

    def test_rejects_unknown_restaurant(self):
        model_result = {
            "overall_note": "",
            "recommendations": [{
                "restaurant_name": "Made Up Restaurant",
                "rank": 1,
                "summary": "Invented.",
                "reasons": [],
                "tradeoffs": [],
            }],
        }
        with self.assertRaises(ValueError):
            validate_recommendations(self.df, model_result, self.profiles)

    def test_rejects_unconfirmed_vegetarian_restaurant(self):
        model_result = {
            "overall_note": "",
            "recommendations": [{
                "restaurant_name": "Limited Menu Bistro",
                "rank": 1,
                "summary": "Maybe suitable.",
                "reasons": [],
                "tradeoffs": [],
            }],
        }
        with self.assertRaises(ValueError):
            validate_recommendations(self.df, model_result, self.profiles)

    def test_preserves_gemini_order(self):
        model_result = {
            "overall_note": "",
            "recommendations": [
                {
                    "restaurant_name": "Quiet Veg Cafe",
                    "rank": 1,
                    "summary": "First.",
                    "reasons": ["Quiet"],
                    "tradeoffs": [],
                },
            ],
        }
        picks, _, _ = validate_recommendations(
            self.df, model_result, self.profiles
        )
        self.assertEqual(picks[0]["summary"], "First.")


if __name__ == "__main__":
    unittest.main()
