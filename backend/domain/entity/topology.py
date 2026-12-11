from dataclasses import dataclass, field
from datetime import timedelta
from enum import IntEnum

from backend.domain.entity.ids import BlockEdgeId, BlockId, InterlockingGroupId, LocationId
from backend.domain.entity.vehicle import Vehicle
from backend.domain.errors import InsufficientBattery


class LocationType(IntEnum):
    YARD = 1
    PLATFORM = 2
    JUNCTION = 3


@dataclass(frozen=True)
class Location:
    id: LocationId
    code: str
    type: LocationType


@dataclass(frozen=True)
class Yard(Location):
    charge_rate: int = 12
    charging_threshold: int = 80

    def check_battery_charging(
        self, vehicle: Vehicle, dwell_time: timedelta
    ) -> None:
        vehicle.battery_level = min(
            100,
            vehicle.battery_level + dwell_time.total_seconds() / self.charge_rate,
        )
        if vehicle.battery_level < self.charging_threshold:
            raise InsufficientBattery()


@dataclass(frozen=True)
class BlockEdge:
    id: BlockEdgeId
    origin_location_id: LocationId
    destination_location_id: LocationId


@dataclass
class Block:
    id: BlockId
    traversal_time: timedelta
    battery_cost: int
    code: str
    edges: list[BlockEdge] = field(default_factory=list)

    def configure_traversal(self, traversal_time: timedelta) -> None:
        self.traversal_time = traversal_time


@dataclass(frozen=True)
class InterlockingGroup:
    id: InterlockingGroupId
    block_ids: frozenset[BlockId] = frozenset()
