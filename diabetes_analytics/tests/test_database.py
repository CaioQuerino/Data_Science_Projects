import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.database.connection import initialize_database
from app.database.models import MealPeriod
from app.domain.glucose.service import GlucoseService
from app.domain.meals.service import MealService
from app.database.repositories.foods import FoodRepository


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        handle.close()
        self.db_path = Path(handle.name)
        initialize_database(self.db_path)

    def tearDown(self):
        self.db_path.unlink(missing_ok=True)

    def test_default_configuration_and_period_constraint(self):
        meal = MealService(self.db_path)
        self.assertEqual(MealPeriod.coerce("almoço"), "ALMOÇO")
        with self.assertRaises(ValueError):
            meal.create_meal("2026-08-11T12:30:00+00:00", "cafe")

    def test_meal_totals_multiply_quantity(self):
        foods = FoodRepository(self.db_path)
        food_id = foods.add_manual("Arroz", 28, protein_g=2.5, fat_g=0.3, fiber_g=1.2, calories_kcal=130)
        meals = MealService(self.db_path)
        meal_id = meals.create_meal("2026-08-11T12:30:00+00:00", MealPeriod.ALMOCO)
        meals.add_item(meal_id, food_id, 2)
        totals = meals.get_meal(meal_id)["totals"]
        self.assertEqual(totals.carbohydrates_g, 56)
        self.assertEqual(totals.protein_g, 5)

    def test_sqlite_rejects_arbitrary_period(self):
        with sqlite3.connect(self.db_path) as connection:
            user_id = connection.execute("SELECT id FROM users LIMIT 1").fetchone()[0]
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("INSERT INTO meals(user_id, consumed_at, period, created_at) VALUES (?, ?, ?, ?)", (user_id, "2026-08-11", "café", "2026-08-11"))

    def test_glucose_history(self):
        service = GlucoseService(self.db_path)
        service.register(145, "2026-08-11T12:30:00+00:00")
        self.assertEqual(service.history()[0]["glucose_mg_dl"], 145)


if __name__ == "__main__":
    unittest.main()
