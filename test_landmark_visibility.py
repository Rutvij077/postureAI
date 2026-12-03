
import unittest
from types import SimpleNamespace

from posture_engine import extract_landmarks


class TestLandmarkVisibility(unittest.TestCase):

    def create_landmarks(self, visibility):
        landmarks = [
            SimpleNamespace(x=0.5, y=0.5, visibility=visibility)
            for _ in range(33)
        ]
        return landmarks

    def test_visible_landmark_is_extracted(self):
        landmarks = self.create_landmarks(0.9)

        points = extract_landmarks(landmarks, 640, 480)

        self.assertIsNotNone(points["left_shoulder"])

    def test_invisible_landmark_is_none(self):
        landmarks = self.create_landmarks(0.2)

        points = extract_landmarks(landmarks, 640, 480)

        self.assertIsNone(points["left_shoulder"])

    def test_visibility_threshold(self):
        landmarks = self.create_landmarks(0.5)

        points = extract_landmarks(landmarks, 640, 480)

        self.assertIsNotNone(points["left_shoulder"])


if __name__ == "__main__":
    unittest.main()
