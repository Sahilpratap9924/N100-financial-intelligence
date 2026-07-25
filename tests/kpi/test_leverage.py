import unittest


class TestLeverage(unittest.TestCase):

    def test_debt_equity(self):

        debt = 500
        equity = 250

        ratio = debt / equity

        self.assertEqual(ratio, 2)

    def test_debt_assets(self):

        debt = 400
        assets = 1000

        ratio = debt / assets

        self.assertEqual(ratio, 0.4)

    def test_interest_coverage(self):

        ebit = 300
        interest = 50

        icr = ebit / interest

        self.assertEqual(icr, 6)


if __name__ == "__main__":
    unittest.main()
