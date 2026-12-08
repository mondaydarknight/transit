from piccolo.columns import BigSerial, Timestamp, Varchar
from piccolo.table import Table


class Vehicle(Table, tablename="vehicle"):
    id = BigSerial(primary_key=True)
    code = Varchar(length=50)
    created_at = Timestamp()
    updated_at = Timestamp()
