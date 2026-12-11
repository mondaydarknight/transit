from backend.infrastructure.persistence.models.schemas.vehicle import Vehicle


class VehicleModel:
    async def list_all(self) -> list[Vehicle]:
        return await Vehicle.objects()

    async def list_by_codes(self, codes: list[str]) -> list[Vehicle]:
        if not codes:
            return []
        return await Vehicle.objects().where(Vehicle.code.is_in(codes))

    async def get_by_id(self, vehicle_id: int) -> Vehicle | None:
        return await Vehicle.objects().where(Vehicle.id == vehicle_id).first()

    async def exists_by_id(self, vehicle_id: int) -> bool:
        row = await Vehicle.objects().where(Vehicle.id == vehicle_id).first()
        return row is not None
