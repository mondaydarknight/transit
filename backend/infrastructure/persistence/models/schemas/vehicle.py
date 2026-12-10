from piccolo.columns import BigSerial, SmallInt, Timestamp, Varchar
from piccolo.table import Table


class Vehicle(Table, tablename="vehicle"):
    id = BigSerial(primary_key=True)
    code = Varchar(length=50)
    battery_level = SmallInt()
    created_at = Timestamp()
    updated_at = Timestamp()
