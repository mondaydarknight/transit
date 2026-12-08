from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from backend.domain.entity.ids import BlockEdgeId, BlockId, ScheduleId, VehicleId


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


@dataclass
class VehicleSchedule:
    id: ScheduleId | None
    vehicle_id: VehicleId
    init_departed_at: datetime
    final_arrived_at: datetime
    legs: list[Leg] = field(default_factory=list)
    created_at: datetime | None = None
    updated_at: datetime | None = None
