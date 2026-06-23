import unittest

class TestGrowth(unittest.TestCase):

    def test_sales_growth(self):

        old = 100
        new = 120

        growth = (
            (new - old) / old
        ) * 100

        self.assertEqual(growth, 20)

    def test_cagr(self):

        start = 100
        end = 200
        years = 5

        cagr = (
            (end/start)**(1/years)-1
        ) * 100

        self.assertAlmostEqual(
            cagr,
            14.87,
            places=2
        )


if __name__ == "__main__":
    unittest.main()