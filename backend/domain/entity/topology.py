from dataclasses import dataclass, field
from datetime import timedelta
from enum import IntEnum

from backend.domain.entity.ids import BlockEdgeId, BlockId, InterlockingGroupId, LocationId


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
class BlockEdge:
    id: BlockEdgeId
    origin_location_id: LocationId
    destination_location_id: LocationId


@dataclass(frozen=True)
class Block:
    id: BlockId
    traversal_time: timedelta
    edges: list[BlockEdge] = field(default_factory=list)


@dataclass(frozen=True)
class InterlockingGroup:
    id: InterlockingGroupId
    block_ids: frozenset[BlockId] = frozenset()
