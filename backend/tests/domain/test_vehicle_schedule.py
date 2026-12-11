import unittest
from datetime import datetime, timedelta, timezone

from backend.domain.entity.ids import (
    BlockEdgeId,
    BlockId,
    InterlockingGroupId,
    LocationId,
    ScheduleId,
    VehicleId,
)
from backend.domain.entity.topology import (
    Block,
    BlockEdge,
    InterlockingGroup,
    Location,
    LocationType,
    Yard,
)
from backend.domain.entity.vehicle import Vehicle
from backend.domain.entity.vehicle_schedule import Leg, ScheduleConflict, VehicleSchedule
from backend.domain.errors import (
    BatteryExhausted,
    BlockInterlocking,
    BlockOccupancy,
    LocationDiscontinuity,
    PastTimeNotAllowed,
    VehicleScheduleExpired,
)


class LegCreateTests(unittest.TestCase):
    def test_create_calculates_departure_and_arrival(self):
        started_at = utc_now() + timedelta(days=1)
        dwell_time = timedelta(seconds=15)
        block = make_block(BlockId(7))
        edge = make_edge(BlockEdgeId(1), LocationId(10), LocationId(11))

        leg = Leg.create(block, edge, started_at, dwell_time)

        self.assertEqual(leg.departed_at, started_at + dwell_time)
        self.assertEqual(leg.arrived_at, started_at + dwell_time + block.traversal_time)
        self.assertEqual(leg.block_edge_id, edge.id)


class VehicleScheduleCreateTests(unittest.TestCase):
    def setUp(self):
        self.init_departed_at = utc_now() + timedelta(days=1)
        self.yard = make_yard(LocationId(10))
        self.platform = make_location(LocationId(11))
        self.edge = make_edge(BlockEdgeId(1), self.yard.id, self.platform.id)
        self.block = make_block(BlockId(1))
        self.vehicle = make_vehicle()
        self.leg = make_leg(self.block.id, self.edge.id, self.init_departed_at)

    def create_schedule(self, **overrides):
        args = {
            "vehicle_id": self.vehicle.id,
            "vehicle": self.vehicle,
            "init_departed_at": self.init_departed_at,
            "legs": [self.leg],
            "block_edges": [self.edge],
            "blocks": [self.block],
            "locations": [self.yard, self.platform],
        }
        args.update(overrides)
        return VehicleSchedule.create(**args)

    def test_create_sets_properties_and_final_arrival(self):
        schedule = self.create_schedule()

        self.assertIsNone(schedule.id)
        self.assertEqual(schedule.vehicle_id, self.vehicle.id)
        self.assertEqual(schedule.init_departed_at, self.init_departed_at)
        self.assertEqual(schedule.final_arrived_at, self.leg.arrived_at)
        self.assertEqual(schedule.legs, [self.leg])
        self.assertEqual(schedule.conflicts, [])

    def test_create_rejects_departure_in_the_past(self):
        with self.assertRaises(PastTimeNotAllowed):
            self.create_schedule(init_departed_at=utc_now() - timedelta(seconds=1))

    def test_create_rejects_disconnected_consecutive_edges(self):
        next_edge = make_edge(BlockEdgeId(2), LocationId(12), LocationId(13))
        second_block = make_block(BlockId(2))
        second_leg = make_leg(second_block.id, next_edge.id, self.leg.arrived_at)

        with self.assertRaises(LocationDiscontinuity):
            self.create_schedule(
                legs=[self.leg, second_leg],
                block_edges=[self.edge, next_edge],
                blocks=[self.block, second_block],
            )

    def test_create_rejects_an_occupied_block(self):
        occupied = make_schedule(
            [make_leg(self.block.id, BlockEdgeId(5), self.leg.departed_at - timedelta(seconds=1))]
        )

        with self.assertRaises(BlockOccupancy):
            self.create_schedule(occupied_schedules=[occupied])

    def test_create_rejects_block_occupied_by_interlocking_group(self):
        occupied = make_schedule(
            [make_leg(BlockId(2), BlockEdgeId(5), self.leg.departed_at - timedelta(seconds=1))]
        )
        group = InterlockingGroup(
            id=InterlockingGroupId(1),
            block_ids=frozenset({self.block.id, BlockId(2)}),
        )

        with self.assertRaises(BlockInterlocking):
            self.create_schedule(
                occupied_schedules=[occupied], interlocking_groups=[group]
            )

    def test_create_records_low_battery_conflict_without_mutating_vehicle(self):
        vehicle = make_vehicle(battery_level=30)

        schedule = self.create_schedule(vehicle=vehicle)

        self.assertIn(ScheduleConflict.LOW_BATTERY_CONFLICT, schedule.conflicts)
        self.assertEqual(vehicle.battery_level, 30)

    def test_create_records_insufficient_battery_conflict(self):
        vehicle = make_vehicle(battery_level=70)

        schedule = self.create_schedule(vehicle=vehicle)

        self.assertIn(
            ScheduleConflict.INSUFFICIENT_BATTERY_CONFLICT,
            schedule.conflicts,
        )

    def test_create_charges_at_yard_before_departure(self):
        vehicle = make_vehicle(battery_level=70)
        leg = make_leg(
            self.block.id,
            self.edge.id,
            self.init_departed_at,
            dwell_time=timedelta(seconds=120),
        )

        schedule = self.create_schedule(vehicle=vehicle, legs=[leg])

        self.assertEqual(schedule.conflicts, [])
        self.assertEqual(vehicle.battery_level, 70)

    def test_create_raises_when_battery_cannot_run_a_block(self):
        vehicle = make_vehicle(battery_level=0)

        with self.assertRaises(BatteryExhausted):
            self.create_schedule(vehicle=vehicle)


class VehicleScheduleRescheduleTests(unittest.TestCase):
    def setUp(self):
        self.vehicle = make_vehicle()
        self.yard = make_yard(LocationId(20))
        self.platform = make_location(LocationId(21))
        self.block = make_block(BlockId(1))
        self.edge = make_edge(BlockEdgeId(1), self.yard.id, self.platform.id)

    def test_reschedule_replaces_schedule_properties_and_legs(self):
        old_start = utc_now() + timedelta(days=1)
        old_leg = make_leg(self.block.id, self.edge.id, old_start)
        schedule = VehicleSchedule.create(
            vehicle_id=self.vehicle.id,
            vehicle=self.vehicle,
            init_departed_at=old_start,
            legs=[old_leg],
            block_edges=[self.edge],
            blocks=[self.block],
            locations=[self.yard, self.platform],
        )
        new_start = old_start + timedelta(hours=1)
        new_leg = make_leg(self.block.id, self.edge.id, new_start)
        next_vehicle = make_vehicle(vehicle_id=VehicleId(4), battery_level=30)

        schedule.reschedule(
            vehicle_id=next_vehicle.id,
            vehicle=next_vehicle,
            init_departed_at=new_start,
            legs=[new_leg],
            block_edges=[self.edge],
            blocks=[self.block],
            locations=[self.yard, self.platform],
        )

        self.assertEqual(schedule.vehicle_id, next_vehicle.id)
        self.assertEqual(schedule.init_departed_at, new_start)
        self.assertEqual(schedule.final_arrived_at, new_leg.arrived_at)
        self.assertEqual(schedule.legs, [new_leg])
        self.assertIn(ScheduleConflict.LOW_BATTERY_CONFLICT, schedule.conflicts)

    def test_reschedule_rejects_expired_schedule(self):
        now = utc_now()
        schedule = VehicleSchedule(
            id=ScheduleId(1),
            vehicle_id=VehicleId(3),
            init_departed_at=now - timedelta(hours=2),
            final_arrived_at=now - timedelta(hours=1),
        )
        new_start = now + timedelta(days=1)
        new_leg = make_leg(self.block.id, self.edge.id, new_start)

        with self.assertRaises(VehicleScheduleExpired):
            schedule.reschedule(
                vehicle_id=self.vehicle.id,
                vehicle=self.vehicle,
                init_departed_at=new_start,
                legs=[new_leg],
                block_edges=[self.edge],
                blocks=[self.block],
                locations=[self.yard, self.platform],
            )


def make_vehicle(vehicle_id=VehicleId(1), battery_level=80):
    return Vehicle(vehicle_id, "V1", battery_level)


def make_block(block_id):
    return Block(
        id=block_id,
        traversal_time=timedelta(seconds=60),
        battery_cost=1,
        code=f"B{int(block_id)}",
    )


def make_edge(edge_id, origin_id, destination_id):
    return BlockEdge(
        id=edge_id,
        origin_location_id=origin_id,
        destination_location_id=destination_id,
    )


def make_yard(location_id):
    return Yard(location_id, "Y", LocationType.YARD)


def make_location(location_id):
    return Location(location_id, f"P{location_id}", LocationType.PLATFORM)


def make_leg(
    block_id,
    edge_id,
    started_at,
    dwell_time=timedelta(seconds=5),
):
    return Leg.create(make_block(block_id), make_edge(edge_id, LocationId(10), LocationId(11)), started_at, dwell_time)


def make_schedule(legs):
    return VehicleSchedule(
        id=ScheduleId(99),
        vehicle_id=VehicleId(9),
        init_departed_at=legs[0].departed_at,
        final_arrived_at=legs[-1].arrived_at,
        legs=legs,
    )


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


if __name__ == "__main__":
    unittest.main()
