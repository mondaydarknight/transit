import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { forkJoin } from 'rxjs';
import { AdminBlock, AdminLocation, ApiError } from '../../core/models';
import { VehicleScheduleApiService } from '../../core/vehicle-schedule-api.service';

@Component({
  standalone: true,
  imports: [RouterLink],
  template: `
    <section class="page-content">
      <div class="page-heading">
        <div>
          <div class="eyebrow">NETWORK / CONFIGURATION</div>
          <h1>Blocks</h1>
          <p class="subtitle">Review track blocks and configure their traversal times.</p>
        </div>
      </div>

      <div class="summary-strip">
        <div class="summary-item">
          <span class="summary-icon blue">▦</span>
          <div><span class="summary-label">TOTAL BLOCKS</span><strong>{{ blocks().length }}</strong></div>
        </div>
        <div class="summary-note"><span class="status-dot"></span> Track configuration</div>
      </div>

      <section class="panel">
        <div class="panel-toolbar">
          <div><h2>Block overview</h2><p>Block identity and connected track edges are read-only here.</p></div>
        </div>
        @if (error()) { <div class="alert alert-error">{{ error() }}</div> }
        <div class="table-wrap">
          <table class="block-table">
            <thead><tr><th>BLOCK</th><th>TRAVERSAL TIME</th><th>CONNECTED EDGES</th><th class="actions-heading">ACTIONS</th></tr></thead>
            <tbody>
              @if (loading()) {
                <tr><td colspan="4" class="empty-state">Loading blocks…</td></tr>
              } @else if (!blocks().length) {
                <tr><td colspan="4" class="empty-state">No blocks are configured.</td></tr>
              } @else {
                @for (block of blocks(); track block.id) {
                  <tr>
                    <td><span class="schedule-id">{{ block.code }}</span><span class="vehicle-id">Block #{{ block.id }}</span></td>
                    <td><span class="time-primary">{{ formatDuration(block.traversal_time) }}</span><span class="time-secondary">{{ block.traversal_time }} seconds</span></td>
                    <td><div class="block-routes">
                      @for (edge of block.edges; track edge.id) {
                        <span class="block-route">{{ locationCodes().get(edge.origin_location_id) ?? 'Unknown' }} → {{ block.code }} → {{ locationCodes().get(edge.destination_location_id) ?? 'Unknown' }}</span>
                      } @empty { <span class="time-secondary">No edges configured</span> }
                    </div></td>
                    <td class="row-actions"><a class="icon-button" [routerLink]="['/admin/blocks', block.id, 'edit']" [attr.aria-label]="'Edit ' + block.code" title="Edit traversal time">✎</a></td>
                  </tr>
                }
              }
            </tbody>
          </table>
        </div>
        <div class="table-footer"><span>Showing {{ blocks().length }} blocks</span><span>Only traversal time can be edited.</span></div>
      </section>
    </section>
  `,
})
export class BlockOverviewComponent implements OnInit {
  private readonly api = inject(VehicleScheduleApiService);
  readonly blocks = signal<AdminBlock[]>([]);
  readonly locations = signal<AdminLocation[]>([]);
  readonly locationCodes = computed(() => new Map(this.locations().map((location) => [location.id, location.code])));
  readonly loading = signal(true);
  readonly error = signal('');

  ngOnInit(): void {
    forkJoin({ blocks: this.api.blocks(), locations: this.api.locations() }).subscribe({
      next: ({ blocks, locations }) => {
        this.blocks.set(blocks);
        this.locations.set(locations);
        this.loading.set(false);
      },
      error: (error: unknown) => {
        this.error.set(this.message(error, 'Could not load blocks.'));
        this.loading.set(false);
      },
    });
  }

  formatDuration(seconds: number): string {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    if (!minutes) return `${remainingSeconds} sec`;
    return remainingSeconds ? `${minutes} min ${remainingSeconds} sec` : `${minutes} min`;
  }

  private message(error: unknown, fallback: string): string {
    const body = (error as { error?: ApiError }).error;
    return body?.message ?? body?.code ?? fallback;
  }
}
