from backend.infrastructure.persistence.models.schemas.block_edge import BlockEdge


class BlockEdgeModel:
    async def list_by_ids(self, block_edge_ids: list[int]) -> list[BlockEdge]:
        if not block_edge_ids:
            return []
        return await BlockEdge.objects().where(BlockEdge.id.is_in(block_edge_ids))

    async def list_by_block_ids(self, block_ids: list[int]) -> list[BlockEdge]:
        if not block_ids:
            return []
        return await BlockEdge.objects().where(BlockEdge.block_id.is_in(block_ids))
