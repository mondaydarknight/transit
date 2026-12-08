from piccolo.columns import BigSerial, Interval, Timestamp, Varchar
from piccolo.table import Table


class Block(Table, tablename="block"):
    id = BigSerial(primary_key=True)
    code = Varchar(length=50)
    traversal_time = Interval()
    created_at = Timestamp()
    updated_at = Timestamp()
