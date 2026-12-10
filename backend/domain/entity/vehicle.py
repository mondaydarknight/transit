from dataclasses import dataclass

from backend.domain.entity.ids import VehicleId


@dataclass(frozen=True)
class Vehicle:
    id: VehicleId
    code: str
    battery_level: int
