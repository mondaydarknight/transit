from __future__ import annotations

from backend.domain.entity.topology import Block
from backend.domain.repository.block_repository import BlockRepository
from backend.infrastructure.persistence.mappers import to_block
from backend.infrastructure.persistence.models.block import BlockModel
from backend.infrastructure.persistence.models.block_edge import BlockEdgeModel
from backend.infrastructure.persistence.models.schemas.block_edge import (
    BlockEdge as SchemaBlockEdge,
)


class PiccoloBlockRepository(BlockRepository):
    def __init__(
        self,
        block_dao: BlockModel | None = None,
        block_edge_dao: BlockEdgeModel | None = None,
    ):
        self.block_dao = block_dao or BlockModel()
        self.block_edge_dao = block_edge_dao or BlockEdgeModel()

    async def get_by_id(self, block_id: int) -> Block | None:
        row = await self.block_dao.get_by_id(block_id)
        if row is None:
            return None
        edges = await self.block_edge_dao.list_by_block_ids([row.id])
        return to_block(row, edges)

    async def list(self, block_edge_ids: list[int]) -> list[Block]:
        requested_edges = await self.block_edge_dao.list_by_ids(block_edge_ids)
        block_ids = list({edge.block_id for edge in requested_edges})
        piccolo_blocks = await self.block_dao.list_by_ids(block_ids)
        edge_rows = await self.block_edge_dao.list_by_block_ids(block_ids)
        edges_by_block: dict[int, list[SchemaBlockEdge]] = {}
        for edge in edge_rows:
            edges_by_block.setdefault(edge.block_id, []).append(edge)
        return [
            to_block(block, edges_by_block.get(block.id, []))
            for block in piccolo_blocks
        ]

    async def list_all(self) -> list[Block]:
        piccolo_blocks = await self.block_dao.list_all()
        if not piccolo_blocks:
            return []

        block_ids = [block.id for block in piccolo_blocks]
        edge_rows = await self.block_edge_dao.list_by_block_ids(block_ids)
        edges_by_block: dict[int, list[SchemaBlockEdge]] = {}
        for edge in edge_rows:
            edges_by_block.setdefault(edge.block_id, []).append(edge)
        return [
            to_block(block, edges_by_block.get(block.id, []))
            for block in piccolo_blocks
        ]

    async def save(self, block: Block) -> None:
        await self.block_dao.update_traversal_time(
            int(block.id), block.traversal_time
        )
