import { Routes } from '@angular/router';
import { VehicleScheduleOverviewComponent } from './features/vehicle-schedules/vehicle-schedule-overview.component';
import { VehicleScheduleEditorComponent } from './features/vehicle-schedules/vehicle-schedule-editor.component';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'admin/vehicle-schedules' },
  {
    path: 'admin/vehicle-schedules',
    component: VehicleScheduleOverviewComponent,
  },
  {
    path: 'admin/vehicle-schedules/new',
    component: VehicleScheduleEditorComponent,
  },
  {
    path: 'admin/vehicle-schedules/:id/edit',
    component: VehicleScheduleEditorComponent,
  },
  { path: '**', redirectTo: 'admin/vehicle-schedules' },
];
