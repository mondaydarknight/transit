from backend.infrastructure.persistence.models.schemas.block import Block
from backend.infrastructure.persistence.models.schemas.block_edge import BlockEdge


class BlockModel:
    async def list_all(self) -> list[Block]:
        return await Block.objects()

    async def list(self, block_edge_ids: list[int]) -> list[Block]:
        if not block_edge_ids:
            return []

        requested_edges = await BlockEdge.objects().where(
            BlockEdge.id.is_in(block_edge_ids)
        )
        block_ids = list({edge.block_id for edge in requested_edges})
        if not block_ids:
            return []

        blocks = await Block.objects().where(Block.id.is_in(block_ids))
        edges = await BlockEdge.objects().where(BlockEdge.block_id.is_in(block_ids))
        edges_by_block: dict[int, list[BlockEdge]] = {}
        for edge in edges:
            edges_by_block.setdefault(edge.block_id, []).append(edge)

        for block in blocks:
            block._edges = edges_by_block.get(block.id, [])
        return blocks
