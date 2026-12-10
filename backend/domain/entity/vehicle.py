from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from backend.domain.entity.ids import VehicleId
from backend.domain.errors import BatteryExhausted

if TYPE_CHECKING:
    from backend.domain.entity.topology import Block


@dataclass
class Vehicle:
    id: VehicleId
    code: str
    battery_level: float
    low_battery_threshold: int = 30

    def is_low_battery(self) -> bool:
        return self.battery_level < self.low_battery_threshold

    def run_block(self, block: Block) -> None:
        if self.battery_level - block.battery_cost < 0:
            raise BatteryExhausted()
        self.battery_level -= block.battery_cost
