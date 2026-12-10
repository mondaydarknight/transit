class DomainError(Exception):
    code = "DOMAIN_ERROR"
    message = "A domain rule was violated"

    def __init__(self):
        super().__init__(self.message)


class BlockOccupancy(DomainError):
    code = "BLOCK_OCCUPANCY"
    message = "The block is occupied by another scheduled vehicle"


class BlockInterlocking(DomainError):
    code = "BLOCK_INTERLOCKING"
    message = "The block is occupied by interlocking group"


class LocationDiscontinuity(DomainError):
    code = "LOCATION_DISCONTINUITY"
    message = "Consecutive schedule legs must connect at the same location"


class PastTimeNotAllowed(DomainError):
    code = "PAST_TIME_NOT_ALLOWED"
    message = "The specified time is in the past"


class InsufficientBattery(DomainError):
    code = "INSUFFICIENT_BATTERY"
    message = "The vehicle is below the required battery level when leaving the yard"


class BatteryExhausted(DomainError):
    code = "BATTERY_EXHAUSTED"
    message = "The vehicle does not have enough battery to complete the schedule"


class VehicleScheduleExpired(DomainError):
    code = "VEHICLE_SCHEDULE_EXPIRED"
    message = "The vehicle schedule is expired"
