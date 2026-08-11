import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.database.connection import initialize_database
from app.domain.glucose.service import GlucoseService
from app.domain.insulin.service import InsulinService
from app.services.analytics import AnalyticsService


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        handle.close()
        self.db_path = Path(handle.name)
        initialize_database(self.db_path)

    def tearDown(self):
        self.db_path.unlink(missing_ok=True)

    def test_iob_decreases_linearly(self):
        insulin = InsulinService(self.db_path)
        insulin.register(4, "2026-08-11T10:00:00+00:00", "rapid")
        self.assertAlmostEqual(insulin.iob_at("2026-08-11T12:00:00+00:00"), 2.0, places=2)
        self.assertAlmostEqual(insulin.iob_at("2026-08-11T14:00:00+00:00"), 0.0, places=2)

    def test_math_result_uses_period_ratio_and_iob(self):
        insulin = InsulinService(self.db_path)
        insulin.register(2, "2026-08-11T11:30:00+00:00", "rapid")
        result = AnalyticsService(self.db_path).calculate_insulin_math(150, 30, "ALMOÇO", "2026-08-11T12:30:00+00:00")
        self.assertAlmostEqual(result.carbohydrate_component_u, 2.0, places=2)
        self.assertGreaterEqual(result.estimated_total_u, 0)

    def test_temporal_split_is_ordered(self):
        from app.ml.preprocessing import split_temporal
        rows = [{"timestamp": f"2026-08-11T{hour:02d}:00:00+00:00"} for hour in range(10)]
        train, test = split_temporal(rows, test_fraction=0.2, min_train=5)
        self.assertLess(train[-1]["timestamp"], test[0]["timestamp"])


if __name__ == "__main__":
    unittest.main()
