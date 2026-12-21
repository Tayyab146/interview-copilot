import unittest
from responses import Responses


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.r = Responses()

    def test_interruption(self):
        r = self.r
        r.append('a','First')
        r.append('a',' partial')
        r.append('b','')
        self.assertEqual(r.visible,'First partial')
        r.append('b','Second')
        r.move(-1)
        self.assertEqual(r.visible,'First partial')
        self.assertFalse(r.append('b',' answer'))
        self.assertFalse(r.append('c','Third'))
        self.assertEqual(r.visible,'First partial')
        r.move(1)
        self.assertEqual(r.visible,'Second answer')
        r.move(100)
        self.assertEqual(r.visible,'Third')
        self.assertTrue(r.append('d','Fourth'))

    def test_reset_and_bounds(self):
        r = self.r
        r.move(-1)
        r.append('a','Answer')
        r.move(-4)
        self.assertEqual(r.index,0)
        r.clear()
        self.assertEqual(r.visible,'')
        self.assertTrue(r.latest)
        self.assertIsNone(r.stream)
