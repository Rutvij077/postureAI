
import unittest
from types import SimpleNamespace

from posture_engine import extract_landmarks


class TestLandmarkCoordinates(unittest.TestCase):

    def create_landmarks(self, x=0.5, y=0.5):
        return [
            SimpleNamespace(
                x=x,
                y=y,
                visibility=0.9
            )
            for _ in range(33)
        ]

    def test_coordinates_convert_to_pixels(self):
        landmarks = self.create_landmarks(0.5, 0.5)

        points = extract_landmarks(landmarks, 640, 480)

        self.assertEqual(points["left_shoulder"], (320, 240))

    def test_zero_coordinates_are_valid(self):
        landmarks = self.create_landmarks(0, 0)

        points = extract_landmarks(landmarks, 640, 480)

        self.assertEqual(points["left_shoulder"], (0, 0))

    def test_out_of_range_coordinates(self):
        landmarks = self.create_landmarks(1.5, 1.5)

        points = extract_landmarks(landmarks, 640, 480)

        self.assertEqual(points["left_shoulder"], (960, 720))


if __name__ == "__main__":
    unittest.main()
