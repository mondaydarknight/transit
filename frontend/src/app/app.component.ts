import { Component, OnInit, inject, signal } from '@angular/core';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { filter } from 'rxjs';

@Component({
  selector: 'transit-root',
  standalone: true,
  imports: [RouterLink, RouterLinkActive, RouterOutlet],
  template: `
    <div class="app-shell">
      <aside class="sidebar">
        <a class="brand" routerLink="/admin/vehicle-schedules">
          <span class="brand-mark">T</span>
          <span><strong>Transit</strong><small>OPERATIONS</small></span>
        </a>
        <div class="nav-label">WORKSPACE</div>
        <a class="nav-link" routerLink="/admin/vehicle-schedules" routerLinkActive="selected">
          <span class="nav-icon">▤</span> Vehicle schedules
        </a>
        <a class="nav-link" routerLink="/admin/blocks" routerLinkActive="selected">
          <span class="nav-icon">▦</span> Blocks
        </a>
        <div class="sidebar-footer"><span class="status-dot"></span> Control center online</div>
      </aside>
      <main class="main-area">
        <header class="topbar">
          <div class="breadcrumb">Administration <span>/</span> {{ currentSection() }}</div>
          <div class="user-chip"><span class="avatar">A</span><span>Administrator</span></div>
        </header>
        <router-outlet />
      </main>
    </div>
  `,
})
export class AppComponent implements OnInit {
  private readonly router = inject(Router);
  readonly currentSection = signal('Vehicle schedules');

  ngOnInit(): void {
    this.setSection(this.router.url);
    this.router.events.pipe(filter((event) => event instanceof NavigationEnd)).subscribe((event) => {
      this.setSection((event as NavigationEnd).urlAfterRedirects);
    });
  }

  private setSection(url: string): void {
    this.currentSection.set(url.startsWith('/admin/blocks') ? 'Blocks' : 'Vehicle schedules');
  }
}
