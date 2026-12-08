from piccolo.columns import BigSerial, ForeignKey, Interval, Timestamp
from piccolo.table import Table

from backend.infrastructure.persistence.models.schemas.block import Block
from backend.infrastructure.persistence.models.schemas.block_edge import BlockEdge
from backend.infrastructure.persistence.models.schemas.vehicle_schedule import VehicleSchedule


class VehicleScheduleLeg(Table, tablename="vehicle_schedule_legs"):
    id = BigSerial(primary_key=True)
    vehicle_schedule_id = ForeignKey(references=VehicleSchedule)
    block_id = ForeignKey(references=Block)
    block_edge_id = ForeignKey(references=BlockEdge)
    arrived_at = Timestamp()
    departed_at = Timestamp()
    exit_dwell_time = Interval()
    created_at = Timestamp()
    updated_at = Timestamp()
