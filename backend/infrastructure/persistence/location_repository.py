from backend.domain.entity.topology import Location
from backend.domain.repository.location_repository import LocationRepository
from backend.infrastructure.persistence.mappers import to_location
from backend.infrastructure.persistence.models.location import LocationModel


class PiccoloLocationRepository(LocationRepository):
    def __init__(self, location_dao: LocationModel | None = None):
        self.location_dao = location_dao or LocationModel()

    async def list(self, location_ids: list[int]) -> list[Location]:
        rows = await self.location_dao.list(location_ids)
        return [to_location(row) for row in rows]
