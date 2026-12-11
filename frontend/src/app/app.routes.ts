import { Routes } from '@angular/router';
import { VehicleScheduleOverviewComponent } from './features/vehicle-schedules/vehicle-schedule-overview.component';
import { VehicleScheduleEditorComponent } from './features/vehicle-schedules/vehicle-schedule-editor.component';
import { BlockOverviewComponent } from './features/blocks/block-overview.component';
import { BlockEditorComponent } from './features/blocks/block-editor.component';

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
  {
    path: 'admin/blocks',
    component: BlockOverviewComponent,
  },
  {
    path: 'admin/blocks/:id/edit',
    component: BlockEditorComponent,
  },
  { path: '**', redirectTo: 'admin/vehicle-schedules' },
];
