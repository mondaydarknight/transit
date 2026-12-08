from backend.infrastructure.persistence.vehicle_schedule_repository import PiccoloVehicleScheduleRepository
from backend.application.service import Service


def get_vehicle_schedule_service() -> Service:
    return Service(PiccoloVehicleScheduleRepository())
