from piccolo.columns import BigSerial, ForeignKey, Timestamp
from piccolo.table import Table

from backend.infrastructure.persistence.models.schemas.block import Block
from backend.infrastructure.persistence.models.schemas.interlocking_group import InterlockingGroup


class InterlockingGroupBlock(Table, tablename="interlocking_group_blocks"):
    id = BigSerial(primary_key=True)
    interlocking_group_id = ForeignKey(references=InterlockingGroup)
    block_id = ForeignKey(references=Block)
    created_at = Timestamp()
    updated_at = Timestamp()
