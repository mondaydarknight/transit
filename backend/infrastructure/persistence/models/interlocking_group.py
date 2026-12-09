from backend.infrastructure.persistence.models.schemas.interlocking_group import (
    InterlockingGroup,
)


class InterlockingGroupModel:
    async def list_by_ids(self, group_ids: list[int]) -> list[InterlockingGroup]:
        if not group_ids:
            return []
        return await InterlockingGroup.objects().where(
            InterlockingGroup.id.is_in(group_ids)
        )
