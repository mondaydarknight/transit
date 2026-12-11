import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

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
        <a class="nav-link active" routerLink="/admin/vehicle-schedules" routerLinkActive="selected">
          <span class="nav-icon">▤</span> Vehicle schedules
        </a>
        <div class="sidebar-footer"><span class="status-dot"></span> Control center online</div>
      </aside>
      <main class="main-area">
        <header class="topbar">
          <div class="breadcrumb">Administration <span>/</span> Vehicle schedules</div>
          <div class="user-chip"><span class="avatar">A</span><span>Administrator</span></div>
        </header>
        <router-outlet />
      </main>
    </div>
  `,
})
export class AppComponent {}
