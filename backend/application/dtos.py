from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

from backend.domain.entity.vehicle_schedule import ScheduleConflict


@dataclass(frozen=True)
class Leg:
    block_id: int
    block_edge_id: int
    arrived_at: datetime
    departed_at: datetime
    exit_dwell_time: timedelta


@dataclass(frozen=True)
class VehicleSchedule:
    id: int
    vehicle_id: int
    init_departed_at: datetime
    final_arrived_at: datetime
    conflicts: list[ScheduleConflict] = field(default_factory=list)
    legs: list[Leg] = field(default_factory=list)


@dataclass(frozen=True)
class LegCommand:
    block_edge_id: int
    exit_dwell_time: timedelta


@dataclass(frozen=True)
class CreateVehicleScheduleCommand:
    vehicle_id: int
    init_departed_at: datetime
    legs: list[LegCommand]


@dataclass(frozen=True)
class UpdateVehicleScheduleCommand:
    vehicle_id: int
    init_departed_at: datetime
    legs: list[LegCommand]


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


@dataclass(frozen=True)
class Sort:
    field: str
    order: SortOrder


@dataclass(frozen=True)
class ListVehicleSchedulesQuery:
    is_active: bool | None
    limit: int
    page: int
    sort: Sort


@dataclass(frozen=True)
class Paging:
    current_page: int
    page_size: int
    total_count: int
    total_pages: int


@dataclass(frozen=True)
class Vehicle:
    id: int
    code: str


@dataclass(frozen=True)
class Location:
    id: int
    code: str


@dataclass(frozen=True)
class BlockEdge:
    id: int
    origin_location_id: int
    destination_location_id: int


@dataclass(frozen=True)
class Block:
    id: int
    code: str
    traversal_time: timedelta
    edges: list[BlockEdge] = field(default_factory=list)


@dataclass(frozen=True)
class PatchBlockCommand:
    traversal_time: timedelta


