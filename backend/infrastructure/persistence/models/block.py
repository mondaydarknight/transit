from datetime import timedelta

from backend.infrastructure.persistence.models.schemas.block import Block


class BlockModel:
    async def get_by_id(self, block_id: int) -> Block | None:
        return await Block.objects().where(Block.id == block_id).first()

    async def list_all(self) -> list[Block]:
        return await Block.objects()

    async def list_by_ids(self, block_ids: list[int]) -> list[Block]:
        if not block_ids:
            return []
        return await Block.objects().where(Block.id.is_in(block_ids))

    async def update_traversal_time(
        self, block_id: int, traversal_time: timedelta
    ) -> None:
        updated = await Block.update(
            {Block.traversal_time: traversal_time}
        ).where(Block.id == block_id).returning(Block.id)
        if not updated:
            raise RuntimeError("Block disappeared before traversal time update")
