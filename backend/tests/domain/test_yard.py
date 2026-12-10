import unittest
from datetime import timedelta

from backend.domain.entity.ids import LocationId, VehicleId
from backend.domain.entity.topology import LocationType, Yard
from backend.domain.entity.vehicle import Vehicle
from backend.domain.errors import InsufficientBattery


class YardTests(unittest.TestCase):
    def setUp(self):
        self.yard = Yard(LocationId(1), "Y", LocationType.YARD)

    def test_charges_vehicle_to_threshold(self):
        vehicle = Vehicle(VehicleId(1), "V1", battery_level=79)

        self.yard.check_battery_charging(vehicle, timedelta(seconds=12))

        self.assertEqual(vehicle.battery_level, 80)

    def test_raises_when_charge_remains_below_threshold(self):
        vehicle = Vehicle(VehicleId(1), "V1", battery_level=70)

        with self.assertRaises(InsufficientBattery):
            self.yard.check_battery_charging(vehicle, timedelta(seconds=108))

        self.assertEqual(vehicle.battery_level, 79)

    def test_caps_charge_at_full_capacity(self):
        vehicle = Vehicle(VehicleId(1), "V1", battery_level=99)

        self.yard.check_battery_charging(vehicle, timedelta(seconds=120))

        self.assertEqual(vehicle.battery_level, 100)
