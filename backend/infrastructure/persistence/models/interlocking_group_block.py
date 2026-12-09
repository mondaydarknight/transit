from backend.infrastructure.persistence.models.schemas.interlocking_group_block import (
    InterlockingGroupBlock,
)


class InterlockingGroupBlockModel:
    async def list_by_block_ids(
        self, block_ids: list[int]
    ) -> list[InterlockingGroupBlock]:
        if not block_ids:
            return []
        return await InterlockingGroupBlock.objects().where(
            InterlockingGroupBlock.block_id.is_in(block_ids)
        )

    async def list_by_group_ids(
        self, group_ids: list[int]
    ) -> list[InterlockingGroupBlock]:
        if not group_ids:
            return []
        return await InterlockingGroupBlock.objects().where(
            InterlockingGroupBlock.interlocking_group_id.is_in(group_ids)
        )
