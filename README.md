# Transit Vehicle Scheduling System

Backend: Python, FastAPI, and Piccolo ORM. Database: PostgreSQL. Frontend: Angular. Docker Compose runs the frontend, API, and database.

## Setup

```bash
# Import database tables
docker compose up -d postgres
docker compose exec -T postgres psql -U postgres -d postgres < backend/db.sql

# Launch services
docker compose up --build

# Stop service
docker-compose down
```

The dashboard is at [http://localhost:4200](http://localhost:4200). The API is at [http://localhost:8000](http://localhost:8000), with interactive OpenAPI documentation at [http://localhost:8000/docs](http://localhost:8000/docs).

Run auto generate job
```bash
docker compose --profile jobs run --rm schedule-generator
```

## Testing

From the repository root, run the backend unit tests with:

```bash
python3 -m unittest discover -s backend/tests
```

## Database schema definition and relationship

The PostgreSQL table definitions, field types, defaults, descriptions, and relationships are documented in [database.md](database.md). The executable schema and initial track data are in [backend/db.sql](backend/db.sql).

## API document

The admin endpoint paths, request and response schemas, examples, query parameters, and error responses are documented in [api.md](api.md).

## Design tradeoff

### One backend service or multiple services

The assignment focuses on vehicle scheduling and does not require independently deployable business domains. A single FastAPI backend with a layered DDD architecture simplifies deployment and inter-component communication while maintaining separation of concerns and dependency inversion across the domain, application, API, and persistence layers. Introducing separate admin_api and transit_svc services would add unnecessary network and operational complexity without a clear need for independent deployment, ownership, or scaling.

### Modeling blocks and directed edges

Block is a topology aggregate that owns its BlockEdge entities, each representing a directed connection between two locations. A schedule leg references both `block_id` and `block_edge_id` to explicitly identify the selected block and traversal direction. This design avoids duplicating edge direction and location IDs within the schedule.

| Modeling option | Fields stored on a schedule leg | Tradeoff |
|---|---|---|
| Block plus direction | `block_id`, `direction` (FORWARD/REVERSE) | Compact when every block has a canonical orientation; requires a direction convention. |
| Separate directed-block entity | `directed_block_id` | Useful when each direction has distinct operational properties; adds a topology entity and persistence model. |
| Block plus edge (selected) | `block_id`, `block_edge_id` | Explicitly selects a directed connection and fits the existing topology model; the composite foreign key enforces consistency. |

### Numeric identifiers in API parameters

Use numeric database IDs for resource path parameters and relationship fields, such as `block_id`, `vehicle_id`, and `block_edge_id`. Primary-key lookups are indexed and consistent with foreign keys, while codes such as `B1` and `V1` remain display values that may change.

### Derive schedule-leg timing

Each schedule leg combines the selected directed edge with its dwell time. Clients provide `block_edge_id` and `exit_dwell_time`; they do not manually submit arrival or departure timestamps. The domain calculates departure from the leg's start time plus dwell, then calculates arrival using the block's configured traversal time. This keeps route and timing together and prevents schedule times from drifting out of sync with block configuration.

## Assumptions

### Topology and schedule timing

- Junctions such as `J1`, `J2`, and `J3` represent intermediate topology nodes that are not explicitly defined as stations or platforms in the component list. They provide explicit origin and destination locations for each directed block edge.
- A schedule leg defines its traversal edge and exit dwell time. Clients provide `block_edge_id` and `exit_dwell_time`, while the system derives arrival and departure times based on the preceding departure time, configured block traversal duration, and exit dwell time. This ensures temporal consistency without allowing clients to directly modify estimated arrival or departure times.

### Conflict definitions and policy

| Conflict | Compared services | Comparison scope | Severity and rule / source |
|---|---|---|---|
| `BLOCK_OCCUPANCY` | Different vehicles | Same block with overlapping occupancy intervals | **Error:** one vehicle may occupy a block at a time (Bonus 1.1). |
| `BLOCK_INTERLOCKING` | Different vehicles | Any blocks in the same interlocking group with overlapping occupancy intervals | **Error:** only one vehicle may occupy a group at a time (Core Interlocking Constraints). |
| `VEHICLE_TIME_OVERLAP` | Same vehicle | Overlapping schedule time windows, regardless of block | **Error:** a vehicle cannot operate two schedules at once (Core Schedule Management). |
| `LOCATION_DISCONTINUITY` | Consecutive legs or schedules | End location differs from the next origin location | **Error:** a vehicle cannot teleport between locations (Core path and service continuity). |
| `LOW_BATTERY_CONFLICT` | One vehicle's ordered timeline | Battery drops below 30 while outside the yard | **Warning:** exactly 30 is allowed (Bonus 1.2). |
| `INSUFFICIENT_BATTERY_CONFLICT` | One vehicle's ordered timeline | Vehicle departs the yard below 80 after available charging dwell | **Warning:** the schedule may still run, but departure charge is below target (Bonus 1.3). |
| `BATTERY_EXHAUSTED` | One vehicle's ordered timeline | Completing a block would take battery below 0 | **Error:** the vehicle cannot complete the route. |

The chosen policy rejects the hard errors above and returns the two battery conditions as warnings. Occupancy and interlocking are physical safety constraints; vehicle time overlap is impossible for one vehicle; and a discontinuous route cannot be operated as submitted. This chooses enforcement over accepting conflicting schedules as warnings, although Bonus 1.1 asks to detect and report block occupancy.

### Battery across schedules

Battery belongs to the vehicle, not to an individual schedule. For accurate multi-schedule evaluation, process each vehicle's schedules in time order: carry the ending battery into its next schedule, apply yard charging during dwell, and check the departure threshold at each yard departure. Ending a schedule in the yard below 80 is allowed; check the next schedule when it departs.

Examples:

| Scenario | Expected result |
|---|---|
| Completes a route without visiting the yard and stays at or above 30 | No battery conflict. |
| Completes a route without visiting the yard and drops below 30 outside the yard | `LOW_BATTERY_CONFLICT`. |
| Cannot complete a block because its cost would take battery below 0 | `BATTERY_EXHAUSTED`. |
| Reaches the yard before dropping below 30, charges to at least 80, then departs | No battery conflict, assuming no earlier threshold violation. |
| Drops below 30 outside the yard before reaching it, then charges | Keep `LOW_BATTERY_CONFLICT` for the schedule. |
| Leaves a yard after too little dwell and has less than 80 | `INSUFFICIENT_BATTERY_CONFLICT`. |
| Passes through a yard with no dwell and departs below 80 | `INSUFFICIENT_BATTERY_CONFLICT`. |
| Ends a schedule in the yard below 80 | No departure conflict on that schedule; check the next departure. |
| A later schedule departs after partial yard charging | Carry forward the previous schedule's battery and check for at least 80 at departure. |

### Auto-generated schedules

The generator creates today's services from 08:00 to 18:00. Each loop starts and ends at the same platform. Add valid directed yard access and return legs when vehicles leave or go to charge, such as Y → B1 → P1A or Y → B2 → P1B, followed by any topology path to the loop's start. These legs use interlocking group 1 and consume battery. Chain a vehicle's services at the same location so its battery state carries forward.

The two circulations have two route start patterns each: S1/S2 are rotations of the P1A–P2A–P3A–P2B loop, and S3/S4 are rotations of the P3B–P2B–P1B–P2A loop.

| Pattern | Directed path |
|---|---|
| S1 | P1A → B3 → B5 → P2A → B6 → B7 → P3A → B10 → B11 → P2B → B12 → B13 → P1A |
| S2 | P2A → B6 → B7 → P3A → B10 → B11 → P2B → B12 → B13 → P1A → B3 → B5 → P2A |
| S3 | P3B → B9 → B11 → P2B → B12 → B14 → P1B → B4 → B5 → P2A → B6 → B8 → P3B |
| S4 | P2B → B12 → B14 → P1B → B4 → B5 → P2A → B6 → B8 → P3B → B9 → B11 → P2B |

| Generator setting | Assumption |
|---|---|
| Vehicles | V1–V4 run the regular patterns; V5 is the relief vehicle for yard charging swaps. |
| Initial / maximum battery | 80 / 100 units. |
| Battery cost | 1 unit per block. |
| Yard charge rate / departure target | 12 seconds per unit / at least 80 units. |
| Block traversal time | 120 seconds for every block. |
| Platform dwell | 60 seconds per platform stop. |
| Station wait target | No more than 5 minutes between arrivals at a station. |

Each loop has 8 blocks, giving 16 minutes of traversal plus 4 minutes of platform dwell: a 20-minute cycle. Stagger the two circulations by 5 minutes and target a 10-minute headway on each to provide 5-minute station-level arrivals. That requires four active vehicles for the two loops, plus V5 as relief.

Five-minute block traversal times cannot meet the 5-minute station-arrival target because of exclusive interlocking occupancy, not platform-to-platform travel time alone. Group 2 (B3, B4, B13, B14) and group 3 (B7, B8, B9, B10) each require their four block times to fit within 10 minutes for that target, so their average must be at most 2.5 minutes. Shared blocks B5, B6, B11, and B12 must each fit within the 5-minute interval. Two-minute blocks meet these limits. Treat occupancy as half-open `[enter, exit)` so one service may enter a block exactly when another exits.

With one unit consumed per block, a vehicle starting at 80 can complete six 8-block loops when it uses one block to enter from the yard and one to return: it reaches the yard at 30. Route-specific repositioning legs may reduce this maximum. A seventh loop without charging drops the battery below 30 outside the yard. Recharging from 30 to 80 takes 10 minutes; V5 can take over at a platform while the outgoing vehicle returns to the yard, subject to block and interlocking constraints.

### Known implementation gaps

The current validation starts each schedule from the vehicle's stored battery level; it does not yet carry battery state across that vehicle's ordered schedules. Location continuity is enforced between legs in one schedule, but not yet between consecutive schedules. Updating a block's traversal time can also make existing schedules overlap; the current block update does not revalidate them. These cases need vehicle-timeline evaluation and stale-schedule detection.

For Bonus 2 map display, a conflict should include its type, severity, vehicle ID, schedule ID, affected node or block ID, time, and message. A low-battery warning should identify the first block and time of each below-30 excursion. The current `conflicts` field stores only enum codes, so it cannot identify a specific occurrence on the map. The conflict detector should retain hard-error severity for stale schedule conflicts even though create/update reject them.
