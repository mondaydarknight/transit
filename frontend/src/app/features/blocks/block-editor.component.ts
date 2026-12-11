import { Component, OnInit, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { forkJoin } from 'rxjs';
import { AdminBlock, AdminLocation, ApiError } from '../../core/models';
import { VehicleScheduleApiService } from '../../core/vehicle-schedule-api.service';

@Component({
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  template: `
    <section class="page-content editor-page">
      <a class="back-link" routerLink="/admin/blocks">← Back to blocks</a>
      <div class="page-heading editor-heading">
        <div>
          <div class="eyebrow">NETWORK / CONFIGURATION</div>
          <h1>Edit block</h1>
          <p class="subtitle">Update the traversal time. Block identity and track edges are read-only.</p>
        </div>
        @if (block()) { <span class="record-pill">BLOCK #{{ block()!.id }}</span> }
      </div>

      @if (error()) { <div class="alert alert-error">{{ error() }}</div> }
      @if (loading()) {
        <section class="panel loading-panel">Loading block…</section>
      } @else if (!block()) {
        <section class="panel loading-panel">Block not found. <a class="back-link" routerLink="/admin/blocks">Return to blocks</a></section>
      } @else {
        <form [formGroup]="form" (ngSubmit)="save()">
          <section class="panel form-panel">
            <div class="section-title"><span class="section-number">01</span><div><h2>Block details</h2><p>These fields identify the configured track segment.</p></div></div>
            <div class="form-grid block-detail-grid">
              <div class="field"><span>Block ID</span><div class="readonly-value">{{ block()!.id }}</div></div>
              <div class="field"><span>Block code</span><div class="readonly-value">{{ block()!.code }}</div></div>
              <div class="field"><span>Connected edges</span><div class="readonly-value block-edge-list">
                @for (edge of block()!.edges; track edge.id) {
                  <span>{{ locationCodes().get(edge.origin_location_id) ?? 'Unknown' }} → {{ block()!.code }} → {{ locationCodes().get(edge.destination_location_id) ?? 'Unknown' }}</span>
                } @empty { <span>No connected edges</span> }
              </div></div>
            </div>
          </section>

          <section class="panel form-panel">
            <div class="section-title"><span class="section-number">02</span><div><h2>Traversal time</h2><p>Set how many seconds a vehicle takes to traverse this block.</p></div></div>
            <div class="form-grid">
              <label class="field"><span>Traversal time (seconds) <em>*</em></span>
                <input type="number" min="1" step="1" formControlName="traversal_time" />
                <small>Must be a positive number of seconds.</small>
              </label>
            </div>
          </section>

          <div class="form-actions"><a class="button button-quiet" routerLink="/admin/blocks">Cancel</a><button class="button button-primary" type="submit" [disabled]="saving() || form.invalid">{{ saving() ? 'Saving…' : 'Save changes' }} <span>→</span></button></div>
        </form>
      }
    </section>
  `,
})
export class BlockEditorComponent implements OnInit {
  private readonly api = inject(VehicleScheduleApiService);
  private readonly fb = inject(FormBuilder);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  readonly block = signal<AdminBlock | null>(null);
  readonly locationCodes = signal(new Map<number, string>());
  readonly loading = signal(true);
  readonly saving = signal(false);
  readonly error = signal('');
  readonly form = this.fb.nonNullable.group({
    traversal_time: [1, [Validators.required, Validators.min(1)]],
  });

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    forkJoin({ blocks: this.api.blocks(), locations: this.api.locations() }).subscribe({
      next: ({ blocks, locations }) => {
        this.locationCodes.set(new Map(locations.map((location) => [location.id, location.code])));
        const selected = blocks.find((block) => block.id === id) ?? null;
        this.block.set(selected);
        if (selected) this.form.patchValue({ traversal_time: selected.traversal_time });
        this.loading.set(false);
      },
      error: (error: unknown) => {
        this.error.set(this.message(error, 'Could not load block details.'));
        this.loading.set(false);
      },
    });
  }

  save(): void {
    const block = this.block();
    if (!block || this.form.invalid || this.saving()) {
      this.form.markAllAsTouched();
      return;
    }
    this.saving.set(true);
    this.error.set('');
    this.api.patchBlock(block.id, { traversal_time: this.form.controls.traversal_time.value }).subscribe({
      next: () => this.router.navigate(['/admin/blocks']),
      error: (error: unknown) => {
        this.error.set(this.message(error, 'Could not update block traversal time.'));
        this.saving.set(false);
      },
    });
  }

  private message(error: unknown, fallback: string): string {
    const body = (error as { error?: ApiError }).error;
    return body?.message ?? body?.code ?? fallback;
  }
}
