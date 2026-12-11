import unittest
from datetime import timedelta

from backend.domain.entity.ids import BlockId, VehicleId
from backend.domain.entity.topology import Block
from backend.domain.entity.vehicle import Vehicle
from backend.domain.errors import BatteryExhausted


class VehicleTests(unittest.TestCase):
    def test_is_low_battery_uses_vehicle_threshold(self):
        vehicle = Vehicle(VehicleId(1), "V1", battery_level=29)

        self.assertTrue(vehicle.is_low_battery())
        vehicle.battery_level = 30
        self.assertFalse(vehicle.is_low_battery())

    def test_run_block_deducts_battery_cost(self):
        vehicle = Vehicle(VehicleId(1), "V1", battery_level=10)
        block = Block(
            BlockId(1),
            traversal_time=timedelta(seconds=30),
            battery_cost=3,
            code="B1",
        )

        vehicle.run_block(block)

        self.assertEqual(vehicle.battery_level, 7)

    def test_run_block_raises_without_deducting_when_battery_is_exhausted(self):
        vehicle = Vehicle(VehicleId(1), "V1", battery_level=2)
        block = Block(
            BlockId(1),
            traversal_time=timedelta(seconds=30),
            battery_cost=3,
            code="B1",
        )

        with self.assertRaises(BatteryExhausted):
            vehicle.run_block(block)

        self.assertEqual(vehicle.battery_level, 2)
