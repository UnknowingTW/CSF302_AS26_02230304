import math
import random
import unittest

from closest import closest_pair, closest_pair_brute


def dist(points, i, j):
    return math.dist(points[i], points[j])


class TestClosest(unittest.TestCase):
    def check_valid(self, points, result):
        d, i, j = result
        self.assertLess(i, j)
        self.assertAlmostEqual(d, dist(points, i, j))

    def test_example_from_brief(self):
        pts = [(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4)]
        d, i, j = closest_pair(pts)
        self.assertAlmostEqual(d, math.sqrt(2))
        self.assertEqual((i, j), (0, 5))
        self.assertEqual(closest_pair_brute(pts)[1:], (0, 5))

    def test_random_against_brute(self):
        rng = random.Random(302)
        for _ in range(1000):
            n = rng.randint(2, 50)
            hi = rng.choice([5, 20, 1000])           # small ranges force ties and duplicates
            pts = [(rng.randint(0, hi), rng.randint(0, hi)) for _ in range(n)]
            fast, slow = closest_pair(pts), closest_pair_brute(pts)
            self.assertAlmostEqual(fast[0], slow[0], msg=str(pts))
            self.check_valid(pts, fast)

    def test_random_floats_against_brute(self):
        rng = random.Random(7)
        for _ in range(500):
            n = rng.randint(2, 50)
            pts = [(rng.uniform(-100, 100), rng.uniform(-100, 100)) for _ in range(n)]
            fast, slow = closest_pair(pts), closest_pair_brute(pts)
            self.assertAlmostEqual(fast[0], slow[0])
            self.check_valid(pts, fast)

    def test_exactly_two_points(self):
        self.assertEqual(closest_pair([(0, 0), (3, 4)]), (5.0, 0, 1))
        self.assertEqual(closest_pair([(3, 4), (0, 0)]), (5.0, 0, 1))
        self.assertEqual(closest_pair_brute([(0, 0), (3, 4)]), (5.0, 0, 1))

    def test_duplicates(self):
        pts = [(1, 1), (5, 5), (9, 2), (5, 5), (7, 7)]
        d, i, j = closest_pair(pts)
        self.assertEqual((d, i, j), (0.0, 1, 3))
        self.assertEqual(closest_pair([(4, 4)] * 10)[0], 0.0)
        self.assertEqual(closest_pair([(4, 4), (4, 4)]), (0.0, 0, 1))

    def test_vertical_line(self):
        pts = [(5, y) for y in (0, 10, 20, 31, 41, 50, 60, 70)]
        d, i, j = closest_pair(pts)
        self.assertEqual(d, 9.0)                       # smallest gap is 50-41 = 9
        self.check_valid(pts, (d, i, j))
        self.assertEqual(d, closest_pair_brute(pts)[0])
        rng = random.Random(1)
        for _ in range(200):
            col = [(3, rng.randint(0, 500)) for _ in range(rng.randint(2, 50))]
            self.assertAlmostEqual(closest_pair(col)[0], closest_pair_brute(col)[0])

    def test_horizontal_line(self):
        pts = [(x, 2) for x in (0, 10, 20, 29, 41, 50)]
        self.assertEqual(closest_pair(pts)[0], 9.0)

    def test_closest_pair_across_dividing_line(self):
        # Left half (x<=4) and right half (x>=5): each half's best distance is 10,
        # the true closest pair (4,50)-(5,50) straddles the line with distance 1.
        left = [(0, 0), (0, 10), (4, 50), (0, 100)]
        right = [(5, 50), (100, 0), (100, 10), (100, 100)]
        pts = left + right
        d, i, j = closest_pair(pts)
        self.assertEqual(d, 1.0)
        self.assertEqual((i, j), (2, 4))
        # shuffled input order must not matter
        rng = random.Random(5)
        for _ in range(50):
            sh = pts[:]
            rng.shuffle(sh)
            d2, a, b = closest_pair(sh)
            self.assertEqual(d2, 1.0)
            self.assertEqual({sh[a], sh[b]}, {(4, 50), (5, 50)})

    def test_pair_on_the_dividing_line_itself(self):
        pts = [(0, 0), (0, 9), (5, 5), (5, 6), (10, 0), (10, 9)]
        self.assertEqual(closest_pair(pts)[0], 1.0)

    def test_negative_coordinates(self):
        pts = [(-5, -5), (-4, -5), (10, 10), (-100, 40)]
        self.assertEqual(closest_pair(pts), (1.0, 0, 1))

    def test_distances_below_one(self):
        # Squared distance is smaller than the distance when d < 1, so a mix-up
        # between dy and dy*dy in the strip loop only shows up on tiny coordinates.
        rng = random.Random(11)
        for _ in range(500):
            n = rng.randint(2, 50)
            pts = [(rng.uniform(0, 0.5), rng.uniform(0, 0.5)) for _ in range(n)]
            fast, slow = closest_pair(pts), closest_pair_brute(pts)
            self.assertAlmostEqual(fast[0], slow[0], places=12)
            self.check_valid(pts, fast)

    def test_too_few_points(self):
        with self.assertRaises(ValueError):
            closest_pair([(1, 1)])
        with self.assertRaises(ValueError):
            closest_pair_brute([])


if __name__ == "__main__":
    unittest.main()
