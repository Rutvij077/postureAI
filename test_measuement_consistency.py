
import unittest

from exercise_rules import EXERCISES
from posture_engine import analyze_exercise_measurements
from test_measurement_coverage import create_synthetic_landmarks


class TestMeasurementConsistency(unittest.TestCase):

    def test_no_duplicate_missing_measurements(self):

        for exercise in EXERCISES:

            with self.subTest(exercise=exercise):

                result = analyze_exercise_measurements(
                    create_synthetic_landmarks(),
                    exercise,
                    640,
                    480
                )

                missing = result["missing_measurements"]

                self.assertEqual(
                    len(missing),
                    len(set(missing))
                )

    def test_status_matches_result_contents(self):

        for exercise in EXERCISES:

            with self.subTest(exercise=exercise):

                result = analyze_exercise_measurements(
                    create_synthetic_landmarks(),
                    exercise,
                    640,
                    480
                )

                if (
                    result["missing_measurements"]
                    or result["unsupported_measurements"]
                ):
                    expected_status = "partial"

                elif result["measurements"]:
                    expected_status = "measurements_available"

                else:
                    expected_status = "no_measurements_available"

                self.assertEqual(
                    result["status"],
                    expected_status
                )

    def test_no_duplicate_unsupported_measurements(self):

        for exercise in EXERCISES:

            with self.subTest(exercise=exercise):

                result = analyze_exercise_measurements(
                    create_synthetic_landmarks(),
                    exercise,
                    640,
                    480
                )

                unsupported = result["unsupported_measurements"]

                self.assertEqual(
                    len(unsupported),
                    len(set(unsupported))
                )


if __name__ == "__main__":
    unittest.main()
