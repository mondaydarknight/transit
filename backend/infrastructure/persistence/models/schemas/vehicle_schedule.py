from piccolo.columns import Array, BigSerial, ForeignKey, SmallInt, Timestamp
from piccolo.table import Table

from backend.infrastructure.persistence.models.schemas.vehicle import Vehicle


class VehicleSchedule(Table, tablename="vehicle_schedule"):
    id = BigSerial(primary_key=True)
    vehicle_id = ForeignKey(references=Vehicle)
    init_departed_at = Timestamp()
    final_arrived_at = Timestamp()
    conflicts = Array(SmallInt(), default=list)
    created_at = Timestamp()
    updated_at = Timestamp()
