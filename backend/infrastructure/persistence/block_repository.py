from backend.domain.entity.topology import Block
from backend.domain.repository.block_repository import BlockRepository
from backend.infrastructure.persistence.mappers import to_block
from backend.infrastructure.persistence.models.block import BlockModel


class PiccoloBlockRepository(BlockRepository):
    def __init__(self, block_dao: BlockModel | None = None):
        self.block_dao = block_dao or BlockModel()

    async def list(self, block_edge_ids: list[int]) -> list[Block]:
        piccolo_blocks = await self.block_dao.list(block_edge_ids)
        return [to_block(block, block._edges) for block in piccolo_blocks]
