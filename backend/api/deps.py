from backend.infrastructure.persistence.vehicle_schedule_repository import PiccoloVehicleScheduleRepository
from backend.infrastructure.persistence.vehicle_repository import PiccoloVehicleRepository
from backend.infrastructure.persistence.block_repository import PiccoloBlockRepository
from backend.infrastructure.persistence.location_repository import PiccoloLocationRepository
from backend.infrastructure.persistence.interlocking_group_repository import (
    PiccoloInterlockingGroupRepository,
)
from backend.application.service import Service


def get_vehicle_schedule_service() -> Service:
    return Service(
        PiccoloVehicleScheduleRepository(),
        PiccoloVehicleRepository(),
        PiccoloBlockRepository(),
        PiccoloInterlockingGroupRepository(),
        PiccoloLocationRepository(),
    )
