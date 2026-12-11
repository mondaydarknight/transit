from enum import Enum

from pydantic import BaseModel, Field, PrivateAttr, model_validator

from backend.application.dtos import Sort, SortOrder


class ErrorResponse(BaseModel):
    code: str
    message: str


class ListVehicleSchedulesRequest(BaseModel):
    model_config = {"extra": "forbid"}

    _sort: Sort = PrivateAttr()

    is_active: bool | None = None
    limit: int = Field(default=20, ge=1, le=100)
    page: int = Field(default=1, ge=1)
    sort: str = Field(
        default="id:asc",
        pattern=r"^(id|vehicle_id|created_at):(asc|desc)$",
    )

    @model_validator(mode="after")
    def parse_sort(self):
        field, order = self.sort.split(":", maxsplit=1)
        self._sort = Sort(field=field, order=SortOrder(order))
        return self

    @property
    def parsed_sort(self) -> Sort:
        return self._sort


class Leg(BaseModel):
    model_config = {"extra": "forbid"}

    block_edge_id: int
    exit_dwell_time: int
    block_id: int | None = None
    arrived_at: int | None = None
    departed_at: int | None = None


class LegInput(BaseModel):
    model_config = {"extra": "forbid"}

    block_edge_id: int = Field(ge=1)
    exit_dwell_time: int = Field(ge=0)


class CreateVehicleScheduleRequest(BaseModel):
    model_config = {"extra": "forbid"}

    vehicle_id: int = Field(ge=1)
    init_departed_at: int = Field(ge=0, le=253402300799)
    legs: list[LegInput] = Field(min_length=1, max_length=20)


class UpdateVehicleScheduleRequest(BaseModel):
    model_config = {"extra": "forbid"}

    vehicle_id: int = Field(ge=1)
    init_departed_at: int = Field(ge=0, le=253402300799)
    legs: list[LegInput] = Field(min_length=1, max_length=20)


class ScheduleConflict(str, Enum):
    LOW_BATTERY_CONFLICT = "LOW_BATTERY_CONFLICT"
    INSUFFICIENT_BATTERY_CONFLICT = "INSUFFICIENT_BATTERY_CONFLICT"


class VehicleSchedule(BaseModel):
    id: int
    vehicle_id: int
    init_departed_at: int
    final_arrived_at: int
    conflicts: list[ScheduleConflict]
    legs: list[Leg]


class Paging(BaseModel):
    current_page: int
    page_size: int
    total_count: int
    total_pages: int


class ListVehicleSchedulesResponse(BaseModel):
    vehicle_schedules: list[VehicleSchedule]
    paging: Paging


class Vehicle(BaseModel):
    id: int
    code: str


class Location(BaseModel):
    id: int
    code: str


class BlockEdge(BaseModel):
    id: int
    origin_location_id: int
    destination_location_id: int


class Block(BaseModel):
    id: int
    code: str
    traversal_time: int
    edges: list[BlockEdge]


class PatchBlockRequest(BaseModel):
    model_config = {"extra": "forbid"}

    traversal_time: int = Field(gt=0)
