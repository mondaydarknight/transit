from backend.infrastructure.persistence.models.schemas.location import Location


class LocationModel:
    async def list_all(self) -> list[Location]:
        return await Location.objects()

    async def list(self, location_ids: list[int]) -> list[Location]:
        if not location_ids:
            return []
        return await Location.objects().where(Location.id.is_in(location_ids))
