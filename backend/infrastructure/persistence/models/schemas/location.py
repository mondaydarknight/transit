from piccolo.columns import BigSerial, SmallInt, Timestamp, Varchar
from piccolo.table import Table


class Location(Table, tablename="location"):
    id = BigSerial(primary_key=True)
    type = SmallInt()
    code = Varchar(length=50)
    created_at = Timestamp()
    updated_at = Timestamp()
