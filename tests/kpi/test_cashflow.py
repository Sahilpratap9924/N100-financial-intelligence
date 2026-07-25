import unittest


class TestCashflow(unittest.TestCase):

    def test_fcf(self):

        cfo = 1000
        investing = -300

        fcf = cfo + investing

        self.assertEqual(fcf, 700)

    def test_cfo_quality(self):

        cfo = 120
        pat = 100

        quality = cfo / pat

        self.assertEqual(quality, 1.2)


if __name__ == "__main__":
    unittest.main()
