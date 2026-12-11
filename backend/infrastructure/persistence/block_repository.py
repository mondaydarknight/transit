from __future__ import annotations

from backend.domain.entity.topology import Block
from backend.domain.repository.block_repository import BlockRepository
from backend.infrastructure.persistence.mappers import to_block
from backend.infrastructure.persistence.models.block import BlockModel
from backend.infrastructure.persistence.models.schemas.block_edge import (
    BlockEdge as SchemaBlockEdge,
)


class PiccoloBlockRepository(BlockRepository):
    def __init__(self, block_dao: BlockModel | None = None):
        self.block_dao = block_dao or BlockModel()

    async def list(self, block_edge_ids: list[int]) -> list[Block]:
        piccolo_blocks = await self.block_dao.list(block_edge_ids)
        return [to_block(block, block._edges) for block in piccolo_blocks]

    async def list_all(self) -> list[Block]:
        piccolo_blocks = await self.block_dao.list_all()
        if not piccolo_blocks:
            return []

        block_ids = [block.id for block in piccolo_blocks]
        edge_rows = await SchemaBlockEdge.objects().where(
            SchemaBlockEdge.block_id.is_in(block_ids)
        )
        edges_by_block: dict[int, list[SchemaBlockEdge]] = {}
        for edge in edge_rows:
            edges_by_block.setdefault(edge.block_id, []).append(edge)
        return [
            to_block(block, edges_by_block.get(block.id, []))
            for block in piccolo_blocks
        ]
