export type ScheduleConflict =
  | 'LOW_BATTERY_CONFLICT'
  | 'INSUFFICIENT_BATTERY_CONFLICT';

export interface VehicleScheduleLeg {
  block_id: number;
  block_edge_id: number;
  arrived_at: number;
  departed_at: number;
  exit_dwell_time: number;
}

export interface VehicleSchedule {
  id: number;
  vehicle_id: number;
  init_departed_at: number;
  final_arrived_at: number;
  conflicts: ScheduleConflict[];
  legs: VehicleScheduleLeg[];
}

export interface SchedulePage {
  vehicle_schedules: VehicleSchedule[];
  paging: {
    current_page: number;
    page_size: number;
    total_count: number;
    total_pages: number;
  };
}

export interface AdminVehicle {
  id: number;
  code: string;
}

export interface AdminLocation {
  id: number;
  code: string;
}

export interface AdminBlock {
  id: number;
  code: string;
  traversal_time: number;
  edges: {
    id: number;
    origin_location_id: number;
    destination_location_id: number;
  }[];
}

export interface LegInput {
  block_edge_id: number;
  exit_dwell_time: number;
}

export interface ScheduleInput {
  vehicle_id: number;
  init_departed_at: number;
  legs: LegInput[];
}

export interface ApiError {
  code?: string;
  message?: string;
}

export interface BlockPatchInput {
  traversal_time: number;
}
