from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import IntEnum
from typing import Sequence

from backend.domain.entity.ids import BlockEdgeId, BlockId, ScheduleId, VehicleId
from backend.domain.entity.topology import Block, BlockEdge, InterlockingGroup
from backend.domain.errors import (
    BlockInterlocking,
    BlockOccupancy,
    LocationDiscontinuity,
    PastTimeNotAllowed,
    VehicleScheduleExpired,
)


class ScheduleConflict(IntEnum):
    LOW_BATTERY_CONFLICT = 1
    INSUFFICIENT_BATTERY_CONFLICT = 2


@dataclass
class Leg:
    block_id: BlockId
    block_edge_id: BlockEdgeId
    arrived_at: datetime
    departed_at: datetime
    exit_dwell_time: timedelta
    id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def create(
        cls,
        block: Block,
        edge: BlockEdge,
        started_at: datetime,
        exit_dwell_time: timedelta,
    ) -> "Leg":
        departed_at = started_at + exit_dwell_time
        arrived_at = departed_at + block.traversal_time
        return cls(
            block_id=block.id,
            block_edge_id=edge.id,
            arrived_at=arrived_at,
            departed_at=departed_at,
            exit_dwell_time=exit_dwell_time,
        )


@dataclass
class VehicleSchedule:
    id: ScheduleId | None
    vehicle_id: VehicleId
    init_departed_at: datetime
    final_arrived_at: datetime
    legs: list[Leg] = field(default_factory=list)
    conflicts: list[ScheduleConflict] = field(default_factory=list)
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def create(
        cls,
        vehicle_id: VehicleId,
        init_departed_at: datetime,
        legs: Sequence[Leg],
        block_edges: Sequence[BlockEdge],
        occupied_schedules: Sequence["VehicleSchedule"] = (),
        interlocking_groups: Sequence["InterlockingGroup"] = (),
    ) -> "VehicleSchedule":
        cls._validate(
            init_departed_at=init_departed_at,
            legs=legs,
            block_edges=block_edges,
            occupied_schedules=occupied_schedules,
            interlocking_groups=interlocking_groups,
        )

        return cls(
            id=None,
            vehicle_id=vehicle_id,
            init_departed_at=init_departed_at,
            final_arrived_at=legs[-1].arrived_at,
            legs=list(legs),
        )

    def reschedule(
        self,
        vehicle_id: VehicleId,
        init_departed_at: datetime,
        legs: Sequence[Leg],
        block_edges: Sequence[BlockEdge],
        occupied_schedules: Sequence["VehicleSchedule"] = (),
        interlocking_groups: Sequence["InterlockingGroup"] = (),
    ) -> None:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if self.final_arrived_at <= now:
            raise VehicleScheduleExpired()

        self._validate(
            init_departed_at=init_departed_at,
            legs=legs,
            block_edges=block_edges,
            occupied_schedules=occupied_schedules,
            interlocking_groups=interlocking_groups,
        )
        self.vehicle_id = vehicle_id
        self.init_departed_at = init_departed_at
        self.final_arrived_at = legs[-1].arrived_at
        self.legs = list(legs)

    @staticmethod
    def _validate(
        init_departed_at: datetime,
        legs: Sequence[Leg],
        block_edges: Sequence[BlockEdge],
        occupied_schedules: Sequence["VehicleSchedule"],
        interlocking_groups: Sequence["InterlockingGroup"],
    ) -> None:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if init_departed_at <= now:
            raise PastTimeNotAllowed()

        for first_edge, second_edge in zip(block_edges, block_edges[1:]):
            if first_edge.destination_location_id != second_edge.origin_location_id:
                raise LocationDiscontinuity()

        interlocking_pairs = {
            (block_id, other_block_id)
            for group in interlocking_groups
            for block_id in group.block_ids
            for other_block_id in group.block_ids
            if block_id != other_block_id
        }
        for occupied_schedule in occupied_schedules:
            for occupied_leg in occupied_schedule.legs:
                for leg in legs:
                    is_overlapping = (
                        occupied_leg.departed_at < leg.arrived_at
                        and leg.departed_at < occupied_leg.arrived_at
                    )
                    if not is_overlapping:
                        continue
                    if occupied_leg.block_id == leg.block_id:
                        raise BlockOccupancy()
                    if (leg.block_id, occupied_leg.block_id) in interlocking_pairs:
                        raise BlockInterlocking()
