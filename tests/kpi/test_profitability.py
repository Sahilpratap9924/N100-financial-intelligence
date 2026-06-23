import unittest

class TestProfitability(unittest.TestCase):

    def test_opm(self):

        sales = 1000
        operating_profit = 250

        opm = (
            operating_profit / sales
        ) * 100

        self.assertEqual(opm, 25)

    def test_npm(self):

        sales = 1000
        net_profit = 100

        npm = (
            net_profit / sales
        ) * 100

        self.assertEqual(npm, 10)

    def test_roe(self):

        net_profit = 120
        equity = 600

        roe = (
            net_profit / equity
        ) * 100

        self.assertEqual(roe, 20)


if __name__ == "__main__":
    unittest.main()