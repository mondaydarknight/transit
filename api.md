# Admin API

Base URL: `http://localhost:8000`. Interactive OpenAPI documentation is available at [`/docs`](http://localhost:8000/docs); the OpenAPI JSON is at `/openapi.json`.

## Response schema

### `ErrorResponse`

| Field | Type | Description |
|---|---|---|
| `code` | string | Machine-readable error code. |
| `message` | string | Human-readable error description. |

Example for an internal error:

```json
{"code":"INTERNAL_ERROR","message":"Internal server error"}
```

## API endpoint specifications

### `GET /admin/vehicles`

Retrieve a list of vehicles.

**Request**

| Part | Definition |
|---|---|
| Path parameters | None. |
| Query parameters | None. |
| Request body | None. |

**Response object: `Vehicle[]`**

| Field | Type | Description |
|---|---|---|
| `id` | integer | Vehicle identifier. |
| `code` | string | Vehicle code, such as `V1`. |

Example:

```json
[{"id":1,"code":"V1"}]
```

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Returns an array of `Vehicle`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

### `GET /admin/locations`

Retrieve a list of locations.

**Request**

| Part | Definition |
|---|---|
| Path parameters | None. |
| Query parameters | None. |
| Request body | None. |

**Response object: `Location[]`**

| Field | Type | Description |
|---|---|---|
| `id` | integer | Location identifier. |
| `code` | string | Location code, such as `Y` or `P1A`. |

Example:

```json
[{"id":1,"code":"Y"},{"id":2,"code":"P1A"}]
```

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Returns an array of `Location`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

### `GET /admin/blocks`

Retrieve a list of blocks.

**Request**

| Part | Definition |
|---|---|
| Path parameters | None. |
| Query parameters | None. |
| Request body | None. |

**Response object: `Block[]`**

| Field | Type | Description |
|---|---|---|
| `id` | integer | Block identifier. |
| `code` | string | Block code, such as `B1`. |
| `traversal_time` | integer | Traversal duration in seconds. |
| `edges` | array of `BlockEdge` | Directed edges belonging to the block. |

Nested `BlockEdge` fields:

| Field | Type | Description |
|---|---|---|
| `id` | integer | Directed edge identifier. |
| `origin_location_id` | integer | Edge origin location. |
| `destination_location_id` | integer | Edge destination location. |

Example:

```json
[
  {
    "id": 1,
    "code": "B1",
    "traversal_time": 120,
    "edges": [
      {"id": 1, "origin_location_id": 1, "destination_location_id": 2},
      {"id": 2, "origin_location_id": 2, "destination_location_id": 1}
    ]
  }
]
```

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Returns an array of `Block`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

### `PATCH /admin/blocks/{block_id}`

Update the specified block.

**Request**

| Part | Definition |
|---|---|
| Path parameter | `block_id`: integer identifier of the block to configure. |
| Query parameters | None. |

Request body: `PatchBlockRequest`.

| Field | Type | Constraints / description |
|---|---|---|
| `traversal_time` | integer | Required; positive number of seconds. |

Example body:

```json
{"traversal_time":180}
```

**Response object: `Block`**

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Returns the updated `Block`. |
| `400` | `INVALID_INPUT` | Traversal time is invalid; returns `ErrorResponse`. |
| `404` | `BLOCK_NOT_FOUND` | Block does not exist; returns `ErrorResponse`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

### `GET /admin/vehicle-schedules`

Retrieve a list of vehicle schedules.

**Request**

| Part | Definition |
|---|---|
| Path parameters | None. |
| Request body | None. |

Query parameters:

| Name | Type | Default | Constraints / meaning |
|---|---|---|---|
| `is_active` | boolean | omitted | Optional activity filter. |
| `limit` | integer | `20` | 1–100 results per page. |
| `page` | integer | `1` | One-based page number; at least 1. |
| `sort` | string | `id:asc` | Format `<field>:<order>`. Fields: `id`, `vehicle_id`, `created_at`; order: `asc` or `desc`. |

Example request: `GET /admin/vehicle-schedules?is_active=true&limit=20&page=1&sort=id:asc`.

**Response object: `ListVehicleSchedulesResponse`**

| Field | Type | Description |
|---|---|---|
| `vehicle_schedules` | array of `VehicleSchedule` | Schedules on the requested page. |
| `paging` | `Paging` | Pagination information. |

Nested `VehicleSchedule` fields:

| Field | Type | Description |
|---|---|---|
| `id` | integer | Schedule identifier. |
| `vehicle_id` | integer | Assigned vehicle identifier. |
| `init_departed_at` | integer | Initial departure Unix timestamp in seconds. |
| `final_arrived_at` | integer | Final arrival Unix timestamp in seconds. |
| `conflicts` | array of strings | Battery warning codes; may be empty. |
| `legs` | array of `VehicleScheduleLeg` | Schedule legs in travel order. |

Nested `VehicleScheduleLeg` fields:

| Field | Type | Description |
|---|---|---|
| `block_id` | integer | Block traversed. |
| `block_edge_id` | integer | Directed block edge selected for the leg. |
| `arrived_at` | integer | Arrival Unix timestamp in seconds. |
| `departed_at` | integer | Departure Unix timestamp in seconds. |
| `exit_dwell_time` | integer | Dwell duration in seconds. |

Nested `Paging` fields:

| Field | Type | Description |
|---|---|---|
| `current_page` | integer | Current one-based page. |
| `page_size` | integer | Maximum results per page. |
| `total_count` | integer | Number of matching records. |
| `total_pages` | integer | Number of available pages. |

Example response:

```json
{
  "vehicle_schedules": [
    {
      "id": 3,
      "vehicle_id": 1,
      "init_departed_at": 1796821200,
      "final_arrived_at": 1796822135,
      "conflicts": [],
      "legs": []
    }
  ],
  "paging": {
    "current_page": 1,
    "page_size": 20,
    "total_count": 1,
    "total_pages": 1
  }
}
```

Supported warning codes in `conflicts` are `LOW_BATTERY_CONFLICT` and `INSUFFICIENT_BATTERY_CONFLICT`.

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Returns `ListVehicleSchedulesResponse`. |
| `400` | `INVALID_INPUT` | Query parameters are invalid; returns `ErrorResponse`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

### `GET /admin/vehicle-schedules/{vehicle_schedule_id}`

Retrieve the specified vehicle schedule.

**Request**

| Part | Definition |
|---|---|
| Path parameter | `vehicle_schedule_id`: integer identifier of the schedule. |
| Query parameters | None. |
| Request body | None. |

**Response object: `VehicleSchedule`**

Uses the `VehicleSchedule` schema, including its `VehicleScheduleLeg` items, defined under `GET /admin/vehicle-schedules`.

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Returns `VehicleSchedule`. |
| `404` | `VEHICLE_SCHEDULE_NOT_FOUND` | Schedule does not exist; returns `ErrorResponse`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

### `POST /admin/vehicle-schedules`

Create a vehicle schedule.

**Request**

| Part | Definition |
|---|---|
| Path parameters | None. |
| Query parameters | None. |

Request body: `VehicleScheduleInput`.

| Field | Type | Constraints / description |
|---|---|---|
| `vehicle_id` | integer | Required; positive vehicle identifier. |
| `init_departed_at` | integer | Required; non-negative Unix timestamp in seconds. |
| `legs` | array of `LegInput` | Required; 1–20 legs in travel order. |

Nested `LegInput` fields:

| Field | Type | Constraints / description |
|---|---|---|
| `block_edge_id` | integer | Required; positive directed edge identifier. |
| `exit_dwell_time` | integer | Required; dwell duration in seconds, zero or greater. |

Example body:

```json
{
  "vehicle_id": 1,
  "init_departed_at": 1796752800,
  "legs": [
    {"block_edge_id": 1, "exit_dwell_time": 30}
  ]
}
```

Each selected edge must exist and the edges must form a connected path.

**Response object: `VehicleSchedule`**

Uses the `VehicleSchedule` schema, including its `VehicleScheduleLeg` items, defined under `GET /admin/vehicle-schedules`.

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `201` | — | Schedule created; returns `VehicleSchedule`. |
| `400` | `INVALID_INPUT` | Request parsing failed or vehicle/edge identifiers are invalid; returns `ErrorResponse`. |
| `422` | `LOCATION_DISCONTINUITY` | Consecutive legs do not connect; returns `ErrorResponse`. |
| `422` | `PAST_TIME_NOT_ALLOWED` | Initial departure is in the past; returns `ErrorResponse`. |
| `422` | `VEHICLE_TIME_OVERLAP` | The vehicle already has a schedule in the time window; returns `ErrorResponse`. |
| `422` | `BLOCK_OCCUPANCY` | Another schedule occupies a requested block during the interval; returns `ErrorResponse`. |
| `422` | `BLOCK_INTERLOCKING` | Another schedule occupies a block in the same interlocking group; returns `ErrorResponse`. |
| `422` | `BATTERY_EXHAUSTED` | The vehicle cannot complete the route with its battery; returns `ErrorResponse`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

Conflicts (`LOW_BATTERY_CONFLICT` and `INSUFFICIENT_BATTERY_CONFLICT`) do not reject creation.

### `PUT /admin/vehicle-schedules/{vehicle_schedule_id}`

Update the specified vehicle schedule.

**Request**

| Part | Definition |
|---|---|
| Path parameter | `vehicle_schedule_id`: integer identifier of the schedule to replace. |
| Query parameters | None. |
| Request body: `VehicleScheduleInput` | Same fields and constraints as `POST /admin/vehicle-schedules`. |

**Response object: `VehicleSchedule`**

Uses the `VehicleSchedule` schema, including its `VehicleScheduleLeg` items, defined under `GET /admin/vehicle-schedules`.

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Schedule updated; returns `VehicleSchedule`. |
| `400` | `INVALID_INPUT` | Request parsing failed or vehicle/edge identifiers are invalid; returns `ErrorResponse`. |
| `404` | `VEHICLE_SCHEDULE_NOT_FOUND` | Schedule does not exist; returns `ErrorResponse`. |
| `422` | `LOCATION_DISCONTINUITY` | Consecutive legs do not connect; returns `ErrorResponse`. |
| `422` | `PAST_TIME_NOT_ALLOWED` | Initial departure is in the past; returns `ErrorResponse`. |
| `422` | `VEHICLE_TIME_OVERLAP` | The vehicle already has a schedule in the time window; returns `ErrorResponse`. |
| `422` | `BLOCK_OCCUPANCY` | Another schedule occupies a requested block during the interval; returns `ErrorResponse`. |
| `422` | `BLOCK_INTERLOCKING` | Another schedule occupies a block in the same interlocking group; returns `ErrorResponse`. |
| `422` | `BATTERY_EXHAUSTED` | The vehicle cannot complete the route with its battery; returns `ErrorResponse`. |
| `422` | `VEHICLE_SCHEDULE_EXPIRED` | The schedule has already expired; returns `ErrorResponse`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |

### `DELETE /admin/vehicle-schedules/{vehicle_schedule_id}`

Delete the specified vehicle schedule.

**Request**

| Part | Definition |
|---|---|
| Path parameter | `vehicle_schedule_id`: integer identifier of the schedule to delete. |
| Query parameters | None. |
| Request body | None. |

**Response object: `EmptyObject`**

Returns `{}`.

**Responses**

| Status | Code | Meaning |
|---|---|---|
| `200` | — | Schedule deleted; returns `EmptyObject`. |
| `404` | `VEHICLE_SCHEDULE_NOT_FOUND` | Schedule does not exist; returns `ErrorResponse`. |
| `500` | `INTERNAL_ERROR` | Unexpected server error; returns `ErrorResponse`. |
