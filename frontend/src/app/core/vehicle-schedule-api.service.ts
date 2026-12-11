import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import {
  ScheduleInput,
  AdminBlock,
  AdminLocation,
  AdminVehicle,
  BlockPatchInput,
  SchedulePage,
  VehicleSchedule,
} from './models';

@Injectable({ providedIn: 'root' })
export class VehicleScheduleApiService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/admin/vehicle-schedules';

  list(isActive: boolean, page: number): Observable<SchedulePage> {
    let params = new HttpParams().set('page', page).set('limit', 20);
    if (isActive) params = params.set('is_active', true);
    return this.http.get<SchedulePage>(this.baseUrl, { params });
  }

  get(id: number): Observable<VehicleSchedule> {
    return this.http.get<VehicleSchedule>(`${this.baseUrl}/${id}`);
  }

  vehicles(): Observable<AdminVehicle[]> {
    return this.http.get<AdminVehicle[]>('/api/admin/vehicles');
  }

  locations(): Observable<AdminLocation[]> {
    return this.http.get<AdminLocation[]>('/api/admin/locations');
  }

  blocks(): Observable<AdminBlock[]> {
    return this.http.get<AdminBlock[]>('/api/admin/blocks');
  }

  patchBlock(id: number, input: BlockPatchInput): Observable<AdminBlock> {
    return this.http.patch<AdminBlock>(`/api/admin/blocks/${id}`, input);
  }

  create(input: ScheduleInput): Observable<VehicleSchedule> {
    return this.http.post<VehicleSchedule>(this.baseUrl, input);
  }

  update(id: number, input: ScheduleInput): Observable<VehicleSchedule> {
    return this.http.put<VehicleSchedule>(`${this.baseUrl}/${id}`, input);
  }

  delete(id: number): Observable<Record<string, never>> {
    return this.http.delete<Record<string, never>>(`${this.baseUrl}/${id}`);
  }
}
