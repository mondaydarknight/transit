import { DatePipe } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { VehicleScheduleApiService } from '../../core/vehicle-schedule-api.service';
import { VehicleSchedule } from '../../core/models';

@Component({
  standalone: true,
  imports: [DatePipe, RouterLink],
  template: `
    <section class="page-content">
      <div class="page-heading">
        <div>
          <div class="eyebrow">OPERATIONS / SCHEDULING</div>
          <h1>Vehicle schedules</h1>
          <p class="subtitle">Plan and manage vehicle runs across the network.</p>
        </div>
        <a class="button button-primary" routerLink="/admin/vehicle-schedules/new">
          <span class="plus">＋</span> Create schedule
        </a>
      </div>

      <div class="summary-strip">
        <div class="summary-item"><span class="summary-icon blue">↗</span><div><span class="summary-label">TOTAL SCHEDULES</span><strong>{{ totalCount() }}</strong></div></div>
        <div class="summary-item"><span class="summary-icon green">✓</span><div><span class="summary-label">ON THIS PAGE</span><strong>{{ schedules().length }}</strong></div></div>
        <div class="summary-note"><span class="status-dot"></span> Schedule service connected</div>
      </div>

      <section class="panel">
        <div class="panel-toolbar">
          <div><h2>Schedule overview</h2><p>Review departure windows and reported conflicts.</p></div>
          <div class="filters">
            <label class="checkbox-control"><input type="checkbox" [checked]="activeOnly()" (change)="setActive($event)" /><span>Active schedules</span></label>
            <button class="button button-secondary" (click)="load(1)" [disabled]="loading()">Search <span>⌕</span></button>
          </div>
        </div>

        @if (error()) { <div class="alert alert-error">{{ error() }}</div> }
        <div class="table-wrap">
          <table>
            <thead><tr><th>SCHEDULE</th><th>INIT DEPARTURE</th><th>FINAL ARRIVAL</th><th>CONFLICTS</th><th class="actions-heading">ACTIONS</th></tr></thead>
            <tbody>
              @if (loading()) {
                <tr><td colspan="5" class="empty-state">Loading schedules…</td></tr>
              } @else if (schedules().length === 0) {
                <tr><td colspan="5" class="empty-state">No vehicle schedules match this search.</td></tr>
              } @else {
                @for (schedule of schedules(); track schedule.id) {
                  <tr>
                    <td><span class="schedule-id">#{{ schedule.id }}</span><span class="vehicle-id">Vehicle {{ schedule.vehicle_id }}</span></td>
                    <td><span class="time-primary">{{ schedule.init_departed_at * 1000 | date:'MMM d, y' }}</span><span class="time-secondary">{{ schedule.init_departed_at * 1000 | date:'HH:mm:ss' }}</span></td>
                    <td><span class="time-primary">{{ schedule.final_arrived_at * 1000 | date:'MMM d, y' }}</span><span class="time-secondary">{{ schedule.final_arrived_at * 1000 | date:'HH:mm:ss' }}</span></td>
                    <td>
                      @if (schedule.conflicts.length) {
                        <div class="conflict-list">@for (conflict of schedule.conflicts; track conflict) { <span class="badge badge-warning">{{ conflict }}</span> }</div>
                      } @else { <span class="badge badge-clear"><span>✓</span> No conflicts</span> }
                    </td>
                    <td class="row-actions">
                      <a class="icon-button" [routerLink]="['/admin/vehicle-schedules', schedule.id, 'edit']" aria-label="Edit schedule" title="Edit">✎</a>
                      <button class="icon-button danger" (click)="remove(schedule)" aria-label="Delete schedule" title="Delete">⌫</button>
                    </td>
                  </tr>
                }
              }
            </tbody>
          </table>
        </div>
        <div class="table-footer">
          <span>Showing {{ schedules().length }} of {{ totalCount() }} schedules</span>
          <div class="pager">
            <button class="button button-quiet" (click)="load(currentPage() - 1)" [disabled]="loading() || currentPage() <= 1">← Previous</button>
            <span>Page <strong>{{ currentPage() }}</strong> of {{ totalPages() }}</span>
            <button class="button button-quiet" (click)="load(currentPage() + 1)" [disabled]="loading() || currentPage() >= totalPages()">Next →</button>
          </div>
        </div>
      </section>
      <div class="page-footnote"><span class="tiny-lock">⌁</span> Schedule changes are validated against vehicle, block, and interlocking constraints.</div>
    </section>
  `,
})
export class VehicleScheduleOverviewComponent implements OnInit {
  private readonly api = inject(VehicleScheduleApiService);
  readonly schedules = signal<VehicleSchedule[]>([]);
  readonly loading = signal(true);
  readonly error = signal('');
  readonly currentPage = signal(1);
  readonly totalPages = signal(1);
  readonly totalCount = signal(0);
  readonly activeOnly = signal(false);

  ngOnInit(): void {
    this.load(1);
  }

  setActive(event: Event): void {
    this.activeOnly.set((event.target as HTMLInputElement).checked);
  }

  load(page: number): void {
    this.loading.set(true);
    this.error.set('');
    this.api.list(this.activeOnly(), page).subscribe({
      next: (result) => {
        this.schedules.set(result.vehicle_schedules);
        this.currentPage.set(result.paging.current_page);
        this.totalPages.set(result.paging.total_pages);
        this.totalCount.set(result.paging.total_count);
        this.loading.set(false);
      },
      error: (err: unknown) => {
        this.error.set(this.message(err, 'Could not load vehicle schedules.'));
        this.loading.set(false);
      },
    });
  }

  remove(schedule: VehicleSchedule): void {
    if (!window.confirm(`Delete vehicle schedule #${schedule.id}?`)) return;
    this.api.delete(schedule.id).subscribe({
      next: () => this.load(this.currentPage()),
      error: (err: unknown) => this.error.set(this.message(err, 'Could not delete the schedule.')),
    });
  }

  private message(error: unknown, fallback: string): string {
    const response = error as { error?: { message?: string; code?: string } };
    return response.error?.message ?? response.error?.code ?? fallback;
  }
}
