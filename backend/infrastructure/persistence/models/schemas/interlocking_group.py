from piccolo.columns import BigSerial, Timestamp
from piccolo.table import Table


class InterlockingGroup(Table, tablename="interlocking_group"):
    id = BigSerial(primary_key=True)
    created_at = Timestamp()
    updated_at = Timestamp()
