
import math
import unittest

from exercise_rules import EXERCISES
from posture_engine import analyze_exercise_measurements

from test_measurement_coverage import create_synthetic_landmarks


class TestMeasurementOutputs(unittest.TestCase):

    def test_measurements_are_finite_numbers(self):

        for exercise in EXERCISES:

            with self.subTest(exercise=exercise):

                landmarks = create_synthetic_landmarks()

                result = analyze_exercise_measurements(
                    landmarks,
                    exercise,
                    640,
                    480
                )

                for key, value in result["measurements"].items():

                    if isinstance(value, bool):
                        continue

                    if isinstance(value, (int, float)):
                        self.assertTrue(math.isfinite(value), key)

    def test_measurement_values_are_not_strings(self):

        for exercise in EXERCISES:

            with self.subTest(exercise=exercise):

                landmarks = create_synthetic_landmarks()

                result = analyze_exercise_measurements(
                    landmarks,
                    exercise,
                    640,
                    480
                )

                for key, value in result["measurements"].items():

                    if value is not None:
                        self.assertIsInstance(
                            value,
                            (int, float, bool),
                            key
                        )


if __name__ == "__main__":
    unittest.main()
