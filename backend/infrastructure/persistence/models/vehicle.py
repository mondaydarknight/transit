from backend.infrastructure.persistence.models.schemas.vehicle import Vehicle


class VehicleModel:
    async def exists_by_id(self, vehicle_id: int) -> bool:
        row = await Vehicle.objects().where(Vehicle.id == vehicle_id).first()
        return row is not None
