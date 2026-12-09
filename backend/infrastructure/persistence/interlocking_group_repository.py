from backend.domain.entity.topology import InterlockingGroup
from backend.domain.repository.interlocking_group_repository import (
    InterlockingGroupRepository,
)
from backend.infrastructure.persistence.mappers import to_interlocking_group
from backend.infrastructure.persistence.models.interlocking_group import (
    InterlockingGroupModel,
)
from backend.infrastructure.persistence.models.interlocking_group_block import (
    InterlockingGroupBlockModel,
)


class PiccoloInterlockingGroupRepository(InterlockingGroupRepository):
    def __init__(
        self,
        interlocking_group_dao: InterlockingGroupModel | None = None,
        block_dao: InterlockingGroupBlockModel | None = None,
    ):
        self.interlocking_group_dao = interlocking_group_dao or InterlockingGroupModel()
        self.block_dao = block_dao or InterlockingGroupBlockModel()

    async def list(self, block_ids: list[int]) -> list[InterlockingGroup]:
        groups = await self.block_dao.list_by_block_ids(block_ids)
        group_ids = {row.interlocking_group_id for row in groups}
        group_rows = await self.interlocking_group_dao.list_by_ids(list(group_ids))
        group_memberships = await self.block_dao.list_by_group_ids(list(group_ids))

        blocks_by_group: dict[int, set[int]] = {}
        for group_membership in group_memberships:
            blocks_by_group.setdefault(
                group_membership.interlocking_group_id, set()
            ).add(
                group_membership.block_id
            )

        return [
            to_interlocking_group(
                row,
                blocks_by_group.get(row.id, set()),
            )
            for row in group_rows
        ]
