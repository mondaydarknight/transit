class AppError(Exception):
    code = "INTERNAL_ERROR"
    message = "Internal server error"

    def __init__(self, code: str | None = None, message: str | None = None):
        self.code = code or self.code
        self.message = message or self.message
        super().__init__(self.message)


class NotFoundError(AppError):
    code = "NOT_FOUND"
    message = "The requested resource does not exist"


class VehicleScheduleNotFound(NotFoundError):
    code = "VEHICLE_SCHEDULE_NOT_FOUND"
    message = "The vehicle schedule does not exist"


class InvalidVehicleID(AppError):
    code = "INVALID_INPUT"
    message = "Invalid vehicle identifier"


class InvalidBlockEdgeIDs(AppError):
    code = "INVALID_INPUT"
    message = "Invalid block edge identifiers"


class BlockNotFound(NotFoundError):
    code = "BLOCK_NOT_FOUND"
    message = "The block does not exist"


class VehicleTimeOverlap(AppError):
    code = "VEHICLE_TIME_OVERLAP"
    message = "The assigned vehicle has a conflicting schedule time window"
