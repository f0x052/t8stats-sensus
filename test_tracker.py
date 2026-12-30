import unittest

from desktop import Reading, Sample, demo_trip, snapshot, tracker, values


class TrackerTest(unittest.TestCase):
    blank = snapshot()

    def setUp(self):
        self.assertTrue(tracker.restore(self.blank, len(self.blank)))

    def test_overlap_and_incoming_energy(self):
        demo_trip()
        v = values()
        self.assertEqual((v["metres"], v["petrolMetres"], v["electricMetres"]),
                         (104000, 70000, 50000))
        self.assertEqual((v["millilitres"], v["outWh"], v["inWh"]), (6000, 12000, 3200))
        self.assertEqual((v["fuelAverage"], v["electricAverage"]), (86, 240))

    def test_pack_polarity_and_charging_while_burning_fuel(self):
        for sign in (1, -1):
            self.setUp()
            tracker.ingest(0, Reading(0, 36000, 0, 0, 360000, sign * 20000, sign))
            tracker.ingest(1000, Reading(1000, 36000, 3600, 0, 360000, -sign * 10000, sign))
            v = values()
            self.assertEqual((v["speedMilli"], v["packMv"], v["packMa"], v["polarity"]),
                             (36000, 360000, -sign * 10000, sign))
            tracker.ingest(2000, Reading(2000, 0, 0, 0, 360000, 0, sign))
            v = values()
            self.assertEqual((v["outWh"], v["inWh"], v["millilitres"]), (2, 1, 1))
            self.assertEqual((v["electricMetres"], v["petrolMetres"], v["metres"]), (10, 10, 20))
        tracker.ingest(3000, Reading(3000, 0, 0, 0, 360000, 5000, 0))
        self.assertFalse(values()["connected"])
        self.assertEqual(values()["packMv"], 0)

    def test_idle_duplicates_gaps_and_clock_wrap(self):
        start = 2**32 - 500
        tracker.sample(start, Sample(start, 0, 3600, 7200))
        tracker.sample(500, Sample(500, 36000, 0, 0))
        tracker.sample(500, Sample(500, 36000, 3600, 3600))
        tracker.sample(1500, Sample(1500, 36000, 3600, 7200))
        tracker.sample(6000, Sample(6000, 36000, 3600, 7200))
        tracker.sample(9000, Sample(6000, 36000, 3600, 7200))
        v = values()
        self.assertFalse(v["connected"])
        self.assertEqual((v["millilitres"], v["outWh"], v["metres"]), (1, 2, 10))
        self.assertEqual((v["fuelAverage"], v["electricAverage"]), (-1, -1))

    def test_history_roundtrip_and_corruption(self):
        self.assertFalse(tracker.archive())
        for n in range(1, 7):
            tracker.sample(0, Sample(0, 3600 * n, 0, 0))
            tracker.sample(1000, Sample(1000, 0, 0, 0))
            self.assertTrue(tracker.archive())
        data = snapshot()
        self.assertTrue(tracker.restore(self.blank, len(self.blank)))
        self.assertTrue(tracker.restore(data, len(data)))
        self.assertFalse(tracker.restore(data[:-1], len(data) - 1))
        damaged = bytearray(data)
        damaged[16] ^= 1
        self.assertFalse(tracker.restore(bytes(damaged), len(data)))
        self.assertEqual(values()["historySize"], 5)
        for n in (6, 5, 4, 3, 2, 0):
            tracker.browse()
            self.assertEqual(values()["metres"], n)
