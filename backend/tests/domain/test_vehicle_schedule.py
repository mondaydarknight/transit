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
from backend.domain.entity.topology import Block, BlockEdge, InterlockingGroup
from backend.domain.entity.vehicle_schedule import Leg, VehicleSchedule
from backend.domain.errors import (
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
        block = Block(
            id=BlockId(7),
            traversal_time=timedelta(seconds=60),
        )
        edge = BlockEdge(
            id=BlockEdgeId(1),
            origin_location_id=LocationId(10),
            destination_location_id=LocationId(11),
        )

        leg = Leg.create(block, edge, started_at, dwell_time)

        self.assertEqual(leg.departed_at, started_at + dwell_time)
        self.assertEqual(
            leg.arrived_at,
            started_at + dwell_time + block.traversal_time,
        )
        self.assertEqual(leg.block_edge_id, edge.id)


class VehicleScheduleCreateTests(unittest.TestCase):
    def setUp(self):
        self.init_departed_at = utc_now() + timedelta(days=1)
        self.edge = BlockEdge(
            id=BlockEdgeId(1),
            origin_location_id=LocationId(10),
            destination_location_id=LocationId(11),
        )
        self.leg = make_leg(BlockId(1), BlockEdgeId(1), self.init_departed_at)

    def test_create_sets_schedule_properties_and_final_arrival(self):
        schedule = VehicleSchedule.create(
            vehicle_id=VehicleId(3),
            init_departed_at=self.init_departed_at,
            legs=[self.leg],
            block_edges=[self.edge],
        )

        self.assertIsNone(schedule.id)
        self.assertEqual(schedule.vehicle_id, VehicleId(3))
        self.assertEqual(schedule.init_departed_at, self.init_departed_at)
        self.assertEqual(schedule.final_arrived_at, self.leg.arrived_at)
        self.assertEqual(schedule.legs, [self.leg])

    def test_create_rejects_departure_in_the_past(self):
        with self.assertRaises(PastTimeNotAllowed):
            VehicleSchedule.create(
                vehicle_id=VehicleId(3),
                init_departed_at=utc_now() - timedelta(seconds=1),
                legs=[self.leg],
                block_edges=[self.edge],
            )

    def test_create_rejects_disconnected_consecutive_edges(self):
        next_edge = BlockEdge(
            id=BlockEdgeId(2),
            origin_location_id=LocationId(12),
            destination_location_id=LocationId(13),
        )
        second_leg = make_leg(BlockId(2), BlockEdgeId(2), self.leg.arrived_at)

        with self.assertRaises(LocationDiscontinuity):
            VehicleSchedule.create(
                vehicle_id=VehicleId(3),
                init_departed_at=self.init_departed_at,
                legs=[self.leg, second_leg],
                block_edges=[self.edge, next_edge],
            )

    def test_create_rejects_an_occupied_block(self):
        occupied = make_schedule(
            [make_leg(BlockId(1), BlockEdgeId(5), self.leg.departed_at - timedelta(seconds=1))]
        )

        with self.assertRaises(BlockOccupancy):
            VehicleSchedule.create(
                vehicle_id=VehicleId(3),
                init_departed_at=self.init_departed_at,
                legs=[self.leg],
                block_edges=[self.edge],
                occupied_schedules=[occupied],
            )

    def test_create_rejects_a_block_occupied_by_its_interlocking_group(self):
        occupied = make_schedule(
            [make_leg(BlockId(2), BlockEdgeId(5), self.leg.departed_at - timedelta(seconds=1))]
        )
        group = InterlockingGroup(
            id=InterlockingGroupId(1),
            block_ids=frozenset({BlockId(1), BlockId(2)}),
        )

        with self.assertRaises(BlockInterlocking):
            VehicleSchedule.create(
                vehicle_id=VehicleId(3),
                init_departed_at=self.init_departed_at,
                legs=[self.leg],
                block_edges=[self.edge],
                occupied_schedules=[occupied],
                interlocking_groups=[group],
            )


class VehicleScheduleRescheduleTests(unittest.TestCase):
    def test_reschedule_replaces_schedule_properties_and_legs(self):
        old_start = utc_now() + timedelta(days=1)
        schedule = make_schedule([make_leg(BlockId(1), BlockEdgeId(1), old_start)])
        new_start = old_start + timedelta(hours=1)
        new_leg = make_leg(BlockId(2), BlockEdgeId(2), new_start)
        new_edge = BlockEdge(
            id=BlockEdgeId(2),
            origin_location_id=LocationId(20),
            destination_location_id=LocationId(21),
        )

        schedule.reschedule(
            vehicle_id=VehicleId(4),
            init_departed_at=new_start,
            legs=[new_leg],
            block_edges=[new_edge],
        )

        self.assertEqual(schedule.vehicle_id, VehicleId(4))
        self.assertEqual(schedule.init_departed_at, new_start)
        self.assertEqual(schedule.final_arrived_at, new_leg.arrived_at)
        self.assertEqual(schedule.legs, [new_leg])

    def test_reschedule_rejects_expired_schedule(self):
        now = utc_now()
        schedule = VehicleSchedule(
            id=ScheduleId(1),
            vehicle_id=VehicleId(3),
            init_departed_at=now - timedelta(hours=2),
            final_arrived_at=now - timedelta(hours=1),
        )
        new_start = now + timedelta(days=1)
        new_leg = make_leg(BlockId(2), BlockEdgeId(2), new_start)
        edge = BlockEdge(
            id=BlockEdgeId(2),
            origin_location_id=LocationId(20),
            destination_location_id=LocationId(21),
        )

        with self.assertRaises(VehicleScheduleExpired):
            schedule.reschedule(
                vehicle_id=VehicleId(4),
                init_departed_at=new_start,
                legs=[new_leg],
                block_edges=[edge],
            )


def make_leg(block_id: BlockId, edge_id: BlockEdgeId, started_at: datetime) -> Leg:
    departed_at = started_at + timedelta(seconds=5)
    return Leg(
        block_id=block_id,
        block_edge_id=edge_id,
        arrived_at=departed_at + timedelta(seconds=60),
        departed_at=departed_at,
        exit_dwell_time=timedelta(seconds=5),
    )


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def make_schedule(legs: list[Leg]) -> VehicleSchedule:
    return VehicleSchedule(
        id=ScheduleId(99),
        vehicle_id=VehicleId(9),
        init_departed_at=legs[0].departed_at,
        final_arrived_at=legs[-1].arrived_at,
        legs=legs,
    )


if __name__ == "__main__":
    unittest.main()
