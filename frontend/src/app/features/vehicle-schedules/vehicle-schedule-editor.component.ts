import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormArray, FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { forkJoin, of } from 'rxjs';
import { AdminBlock, AdminLocation, AdminVehicle, ApiError, ScheduleInput, VehicleSchedule } from '../../core/models';
import { VehicleScheduleApiService } from '../../core/vehicle-schedule-api.service';

@Component({
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  template: `
    <section class="page-content editor-page">
      <a class="back-link" routerLink="/admin/vehicle-schedules">← Back to schedules</a>
      <div class="page-heading editor-heading">
        <div>
          <div class="eyebrow">OPERATIONS / SCHEDULING</div>
          <h1>{{ isEdit() ? 'Edit schedule' : 'Create schedule' }}</h1>
          <p class="subtitle">Configure the vehicle, departure time, and ordered track legs.</p>
        </div>
        @if (scheduleId()) { <span class="record-pill">SCHEDULE #{{ scheduleId() }}</span> }
      </div>

      @if (error()) { <div class="alert alert-error">{{ error() }}</div> }
      @if (loading()) {
        <section class="panel loading-panel">Loading schedule options…</section>
      } @else {
        <form [formGroup]="form" (ngSubmit)="save()">
          <section class="panel form-panel">
            <div class="section-title"><span class="section-number">01</span><div><h2>Run details</h2><p>Choose the vehicle and its scheduled first departure.</p></div></div>
            <div class="form-grid">
              <label class="field"><span>Vehicle <em>*</em></span>
                <select formControlName="vehicle_id">
                  <option value="" disabled>Select a vehicle</option>
                  @for (vehicle of vehicles(); track vehicle.id) { <option [value]="vehicle.id">{{ vehicle.code }}</option> }
                </select>
              </label>
              <label class="field"><span>Initial departure <em>*</em></span>
                <input type="datetime-local" step="1" formControlName="init_departed_at" />
                <small>Displayed in your local time; sent to the API as a Unix timestamp.</small>
              </label>
            </div>
          </section>

          <section class="panel form-panel legs-panel">
            <div class="section-title section-title-row"><div class="section-title"><span class="section-number">02</span><div><h2>Schedule legs</h2><p>Build the ordered route one directed block edge at a time.</p></div></div><button class="button button-secondary" type="button" (click)="addLeg()" [disabled]="legs.length >= 20">＋ Add leg</button></div>
            <div class="leg-head"><span>LEG</span><span>BLOCK EDGE / ROUTE</span><span>DWELL (SEC)</span><span></span></div>
            <div formArrayName="legs" class="leg-list">
              @for (leg of legs.controls; track $index; let i = $index) {
                <div class="leg-row" [formGroupName]="i">
                  <div class="leg-index">{{ (i + 1).toString().padStart(2, '0') }}</div>
                  <label class="field route-field"><span class="mobile-label">Block edge</span>
                    <select formControlName="block_edge_id">
                      <option value="" disabled>Select a route segment</option>
                      @for (edge of edgeOptions(); track edge.id) { <option [value]="edge.id">{{ edge.label }}</option> }
                    </select>
                  </label>
                  <label class="field dwell-field"><span class="mobile-label">Dwell time (seconds)</span><input type="number" min="0" step="1" formControlName="exit_dwell_time" /></label>
                  <button class="icon-button remove-leg" type="button" (click)="removeLeg(i)" [disabled]="legs.length <= 1" aria-label="Remove leg">×</button>
                </div>
              }
            </div>
            <div class="legs-note"><span>ⓘ</span> Legs are evaluated in order. Each selected edge preserves the network’s direction.</div>
          </section>

          <div class="form-actions"><a class="button button-quiet" routerLink="/admin/vehicle-schedules">Cancel</a><button class="button button-primary" type="submit" [disabled]="saving() || form.invalid">{{ saving() ? 'Saving…' : (isEdit() ? 'Save changes' : 'Create schedule') }} <span>→</span></button></div>
        </form>
      }
    </section>
  `,
})
export class VehicleScheduleEditorComponent implements OnInit {
  private readonly api = inject(VehicleScheduleApiService);
  private readonly fb = inject(FormBuilder);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  readonly scheduleId = signal<number | null>(null);
  readonly isEdit = computed(() => this.scheduleId() !== null);
  readonly vehicles = signal<AdminVehicle[]>([]);
  readonly locations = signal<AdminLocation[]>([]);
  readonly blocks = signal<AdminBlock[]>([]);
  readonly loading = signal(true);
  readonly saving = signal(false);
  readonly error = signal('');
  readonly form = this.fb.group({
    vehicle_id: ['', Validators.required],
    init_departed_at: ['', Validators.required],
    legs: this.fb.array([this.newLeg()]),
  });

  get legs(): FormArray {
    return this.form.controls.legs as FormArray;
  }

  readonly edgeOptions = computed(() => {
    const locations = new Map(this.locations().map((location) => [location.id, location.code]));
    return this.blocks().flatMap((block) =>
      block.edges.map((edge) => ({
        id: edge.id,
        label: `${locations.get(edge.origin_location_id) ?? '?'} → ${block.code} → ${locations.get(edge.destination_location_id) ?? '?'}`,
      })),
    );
  });

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    this.scheduleId.set(Number.isFinite(id) && id > 0 ? id : null);
    const scheduleRequest = this.scheduleId() ? this.api.get(this.scheduleId()!) : of(null);
    forkJoin({
      vehicles: this.api.vehicles(),
      locations: this.api.locations(),
      blocks: this.api.blocks(),
      schedule: scheduleRequest,
    }).subscribe({
      next: ({ vehicles, locations, blocks, schedule }) => {
        this.vehicles.set(vehicles);
        this.locations.set(locations);
        this.blocks.set(blocks);
        if (schedule) this.loadSchedule(schedule);
        else this.form.patchValue({ init_departed_at: this.localDateTime(new Date(Date.now() + 60 * 60 * 1000)) });
        this.loading.set(false);
      },
      error: (err: unknown) => {
        this.error.set(this.errorMessage(err, 'Could not load schedule options.'));
        this.loading.set(false);
      },
    });
  }

  addLeg(): void {
    if (this.legs.length < 20) this.legs.push(this.newLeg());
  }

  removeLeg(index: number): void {
    if (this.legs.length > 1) this.legs.removeAt(index);
  }

  save(): void {
    if (this.form.invalid || this.saving()) {
      this.form.markAllAsTouched();
      return;
    }
    const value = this.form.getRawValue();
    const departureValue = value.init_departed_at;
    if (!departureValue) return;
    const input: ScheduleInput = {
      vehicle_id: Number(value.vehicle_id),
      init_departed_at: Math.floor(new Date(departureValue).getTime() / 1000),
      legs: value.legs.map((leg) => ({
        block_edge_id: Number(leg.block_edge_id),
        exit_dwell_time: Number(leg.exit_dwell_time),
      })),
    };
    this.saving.set(true);
    this.error.set('');
    const request = this.scheduleId()
      ? this.api.update(this.scheduleId()!, input)
      : this.api.create(input);
    request.subscribe({
      next: () => this.router.navigate(['/admin/vehicle-schedules']),
      error: (err: unknown) => {
        this.error.set(this.errorMessage(err, 'Could not save the vehicle schedule.'));
        this.saving.set(false);
      },
    });
  }

  private newLeg() {
    return this.fb.group({
      block_edge_id: ['', Validators.required],
      exit_dwell_time: [60, [Validators.required, Validators.min(0)]],
    });
  }

  private loadSchedule(schedule: VehicleSchedule): void {
    this.form.patchValue({
      vehicle_id: String(schedule.vehicle_id),
      init_departed_at: this.localDateTime(new Date(schedule.init_departed_at * 1000)),
    });
    this.legs.clear();
    for (const leg of schedule.legs) {
      this.legs.push(
        this.fb.group({
          block_edge_id: [String(leg.block_edge_id), Validators.required],
          exit_dwell_time: [leg.exit_dwell_time, [Validators.required, Validators.min(0)]],
        }),
      );
    }
  }

  private localDateTime(value: Date): string {
    const shifted = new Date(value.getTime() - value.getTimezoneOffset() * 60_000);
    return shifted.toISOString().slice(0, 19);
  }

  private errorMessage(error: unknown, fallback: string): string {
    const body = (error as { error?: ApiError }).error;
    return body?.message ?? body?.code ?? fallback;
  }
}
