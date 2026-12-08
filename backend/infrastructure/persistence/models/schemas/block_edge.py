from piccolo.columns import BigSerial, ForeignKey, Timestamp
from piccolo.table import Table

from backend.infrastructure.persistence.models.schemas.block import Block
from backend.infrastructure.persistence.models.schemas.location import Location


class BlockEdge(Table, tablename="block_edge"):
    id = BigSerial(primary_key=True)
    block_id = ForeignKey(references=Block)
    origin_location_id = ForeignKey(references=Location)
    destination_location_id = ForeignKey(references=Location)
    created_at = Timestamp()
    updated_at = Timestamp()
