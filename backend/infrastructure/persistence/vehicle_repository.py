from backend.domain.entity.vehicle import Vehicle
from backend.domain.repository.vehicle_repository import VehicleRepository
from backend.infrastructure.persistence.mappers import to_vehicle
from backend.infrastructure.persistence.models.vehicle import VehicleModel


class PiccoloVehicleRepository(VehicleRepository):
    def __init__(self, vehicle_dao: VehicleModel | None = None):
        self.vehicle_dao = vehicle_dao or VehicleModel()

    async def get_by_id(self, vehicle_id: int) -> Vehicle | None:
        row = await self.vehicle_dao.get_by_id(vehicle_id)
        return to_vehicle(row) if row is not None else None

    async def exists_by_id(self, vehicle_id: int) -> bool:
        return await self.vehicle_dao.exists_by_id(vehicle_id)

    async def list_by_codes(self, codes: list[str]) -> list[Vehicle]:
        rows = await self.vehicle_dao.list_by_codes(codes)
        return [to_vehicle(row) for row in rows]

    async def list_all(self) -> list[Vehicle]:
        rows = await self.vehicle_dao.list_all()
        return [to_vehicle(row) for row in rows]
