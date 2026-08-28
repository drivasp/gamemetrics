import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule, CurrencyPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { RouterLink } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { AuthService } from '../../services/auth.service';

interface AdminPartner {
  partner_id: string;
  company_name: string;
  contact_email: string;
  status: string;
  publisher_share_pct: number;
  platform_take_rate_pct: number;
  games_count: number;
  gross_revenue: number;
  platform_fee: number;
  publisher_net: number;
  sales: number;
  units_sold: number;
  refund_count: number;
}

interface AdminDashboard {
  ok: boolean;
  gmv: number;
  platform_revenue: number;
  publisher_payouts_owed: number;
  units_sold: number;
  refund_count: number;
  partners_count: number;
  partners_active: number;
  partners: AdminPartner[];
  recent_entries: Array<{
    entry_type: string;
    game_name: string;
    partner_id: string;
    gross_amount: number;
    platform_fee_amount: number;
    publisher_net_amount: number;
    created_at: number;
  }>;
  note: string;
}

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, MatIconModule, CurrencyPipe],
  template: `
    <div class="admin-page">
      <header>
        <a routerLink="/store">← Tienda</a>
        <a routerLink="/admin/coupons" class="config-link">Cupones</a>
        <a routerLink="/admin/discount-config" class="config-link">Config. descuentos</a>
        <h1>
          <mat-icon>admin_panel_settings</mat-icon>
          Admin GameMetrics
        </h1>
        <p class="sub">Economía B2B · GMV · payouts · publishers</p>
      </header>

      <div *ngIf="loading" class="state">Cargando dashboard...</div>
      <div *ngIf="!loading && error" class="state err">{{ error }}</div>

      <ng-container *ngIf="!loading && ok && dash">
        <section class="kpi-row">
          <div class="kpi">
            <span>GMV total</span>
            <strong>{{ dash.gmv | currency:'USD':'symbol':'1.2-2' }}</strong>
          </div>
          <div class="kpi highlight">
            <span>Ingresos GameMetrics</span>
            <strong>{{ dash.platform_revenue | currency:'USD':'symbol':'1.2-2' }}</strong>
            <small>Take rate acumulado</small>
          </div>
          <div class="kpi">
            <span>Adeudado publishers</span>
            <strong>{{ dash.publisher_payouts_owed | currency:'USD':'symbol':'1.2-2' }}</strong>
          </div>
          <div class="kpi">
            <span>Partners</span>
            <strong>{{ dash.partners_active }} / {{ dash.partners_count }}</strong>
          </div>
        </section>

        <section class="card">
          <h2>Claims de juegos (revisión)</h2>
          <p class="hint">Como Steamworks: el publisher solicita ownership; GameMetrics aprueba o rechaza. Solo los aprobados generan ingresos.</p>
          <article *ngFor="let c of claims" class="row claim-row">
            <div>
              <strong>{{ c.game_name }}</strong>
              <p>{{ c.company_name }} · {{ c.contact_email }}</p>
            </div>
            <div class="claim-actions">
              <button type="button" class="linkish" (click)="decideClaim(c.partner_game_id, true)" [disabled]="claimBusy">Aprobar</button>
              <button type="button" class="reject" (click)="decideClaim(c.partner_game_id, false)" [disabled]="claimBusy">Rechazar</button>
            </div>
          </article>
          <p class="empty" *ngIf="!claims.length">No hay claims pendientes.</p>
          <p class="ok" *ngIf="claimMsg">{{ claimMsg }}</p>
          <p class="err" *ngIf="claimErr">{{ claimErr }}</p>
        </section>

        <section class="card">
          <h2>Liquidar publisher (payout)</h2>
          <p class="hint">Como Steam: pagas el saldo disponible. Manual + referencia, o Stripe Connect.</p>
          <div class="payout-form">
            <select [(ngModel)]="payoutPartnerId">
              <option value="">Selecciona partner</option>
              <option *ngFor="let p of dash.partners" [value]="p.partner_id">
                {{ p.company_name }} ({{ p.partner_id }})
              </option>
            </select>
            <input type="number" step="0.01" [(ngModel)]="payoutAmount" placeholder="Monto USD">
            <input [(ngModel)]="payoutReference" placeholder="Referencia">
            <select [(ngModel)]="payoutMethod">
              <option value="manual">Manual</option>
              <option value="stripe_connect">Stripe Connect</option>
              <option value="sandbox_fail">Sandbox fail (test)</option>
            </select>
            <button type="button" (click)="submitPayout()" [disabled]="payoutBusy">
              {{ payoutBusy ? 'Procesando…' : 'Marcar pagado' }}
            </button>
          </div>
          <p class="ok" *ngIf="payoutMsg">{{ payoutMsg }}</p>
          <p class="err" *ngIf="payoutErr">{{ payoutErr }}</p>
          <article *ngFor="let pay of payouts" class="row">
            <div>
              <strong>{{ pay.status }} · {{ pay.method }} · {{ pay.partner_id }}</strong>
              <p>{{ pay.reference }}</p>
            </div>
            <span class="net">{{ pay.amount | currency:'USD':'symbol':'1.2-2' }}</span>
          </article>
        </section>

        <section class="card">
          <h2>Auditoría / fraude</h2>
          <article *ngFor="let a of auditItems" class="row">
            <div>
              <strong>{{ a.action }}</strong>
              <p>{{ a.entity_type }} {{ a.entity_id }} · actor {{ a.actor_id }}</p>
            </div>
            <span>{{ a.amount }}</span>
          </article>
          <p class="empty" *ngIf="!auditItems.length">Sin eventos de auditoría.</p>
          <h3>Fraud events</h3>
          <article *ngFor="let f of fraudEvents" class="row">
            <div>
              <strong>{{ f.action }} · score {{ f.risk_score }}</strong>
              <p>{{ f.reason }} · {{ f.user_id }}</p>
            </div>
          </article>
        </section>

        <section class="card">
          <h2>Publishers</h2>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Compañía</th>
                  <th>Estado</th>
                  <th>Share</th>
                  <th>Take</th>
                  <th>GMV</th>
                  <th>Neto</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                <tr *ngFor="let p of dash.partners">
                  <td>
                    <strong>{{ p.company_name }}</strong>
                    <small>{{ p.contact_email }}</small>
                  </td>
                  <td>
                    <span class="badge" [class.active]="p.status === 'active'">{{ p.status }}</span>
                  </td>
                  <td>{{ p.publisher_share_pct }}%</td>
                  <td>{{ p.platform_take_rate_pct }}%</td>
                  <td>{{ p.gross_revenue | currency:'USD':'symbol':'1.2-2' }}</td>
                  <td class="net">{{ p.publisher_net | currency:'USD':'symbol':'1.2-2' }}</td>
                  <td><button type="button" class="linkish" (click)="prefillPayout(p)">Pagar</button></td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <p class="hint">{{ dash.note }}</p>
      </ng-container>
    </div>
  `,
  styles: [`
    :host { display: block; width: 100%; background: var(--steam-bg-primary); min-height: 100vh; }
    .admin-page { max-width: 1100px; margin: 0 auto; padding: 32px 20px 60px; color: var(--steam-text-secondary); }
    header a { color: var(--steam-accent); text-decoration: none; font-size: 0.85rem; }
    header .config-link { margin-left: 16px; color: var(--brand-data); }
    h1 { display: flex; align-items: center; gap: 8px; color: var(--steam-text-primary); font-size: 1.5rem; margin: 12px 0 4px; }
    .sub { color: var(--steam-text-muted); margin: 0 0 24px; }
    .kpi-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin-bottom: 20px; }
    .kpi { background: var(--steam-bg-secondary); border: 1px solid var(--steam-border-color); border-radius: 4px; padding: 16px; }
    .kpi span { display: block; color: var(--steam-text-muted); font-size: 0.72rem; text-transform: uppercase; }
    .kpi strong { display: block; color: var(--steam-text-primary); font-size: 1.35rem; margin-top: 6px; }
    .kpi.highlight { border-color: var(--auth-accent); }
    .kpi.highlight strong { color: #ff9bb0; }
    .card { background: var(--steam-bg-secondary); border: 1px solid var(--steam-border-color); border-radius: 4px; padding: 20px; margin-bottom: 16px; }
    h2 { color: var(--steam-text-primary); font-size: 1rem; margin: 0 0 14px; }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
    th { text-align: left; color: var(--steam-text-muted); padding: 8px 10px; border-bottom: 1px solid var(--steam-border-color); }
    td { padding: 10px; border-bottom: 1px solid rgba(42,71,94,0.5); }
    td strong { display: block; color: var(--steam-text-primary); }
    td small { display: block; color: #6b7785; font-size: 0.72rem; }
    .net { color: var(--steam-price); }
    .badge { display: inline-block; padding: 2px 8px; border-radius: 3px; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; background: #3d2a2a; color: #ff9b9b; }
    .badge.active { background: #1a3d1a; color: var(--steam-price); }
    .row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid var(--steam-border-color); }
    .row p { margin: 4px 0 0; color: var(--steam-text-muted); font-size: 0.78rem; }
    .hint { color: var(--steam-text-muted); font-size: 0.85rem; }
    .state { padding: 40px 0; text-align: center; color: var(--steam-text-muted); }
    .err { color: var(--steam-negative); } .ok { color: var(--steam-price); }
    .payout-form { display: grid; grid-template-columns: 2fr 1fr 1.5fr 1fr auto; gap: 8px; margin-bottom: 12px; }
    .payout-form input, .payout-form select { background: #0f1a24; border: 1px solid var(--steam-border-color); color: var(--steam-text-primary); padding: 8px; border-radius: 3px; }
    .payout-form button, .linkish { background: linear-gradient(90deg, #75b022, #588a1b); border: none; color: var(--steam-text-primary); font-weight: 700; padding: 8px 12px; border-radius: 3px; cursor: pointer; }
    .linkish { padding: 4px 8px; font-size: 0.75rem; }
    .reject { background: #3d2a2a !important; color: #ff9b9b !important; border: none; font-weight: 700; padding: 4px 8px; border-radius: 3px; cursor: pointer; font-size: 0.75rem; margin-left: 6px; }
    .claim-actions { display: flex; align-items: center; }
    .empty { color: var(--steam-text-muted); font-size: 0.85rem; }
    @media (max-width: 900px) { .payout-form { grid-template-columns: 1fr; } }
  `],
})
export class AdminComponent implements OnInit {
  private http = inject(HttpClient);
  private auth = inject(AuthService);
  private cdr = inject(ChangeDetectorRef);

  loading = true;
  ok = false;
  error = '';
  dash: AdminDashboard | null = null;
  payouts: any[] = [];
  claims: any[] = [];
  claimBusy = false;
  claimMsg = '';
  claimErr = '';
  payoutPartnerId = '';
  payoutAmount: number | null = null;
  payoutReference = '';
  payoutMethod = 'manual';
  payoutBusy = false;
  payoutMsg = '';
  payoutErr = '';
  auditItems: any[] = [];
  fraudEvents: any[] = [];

  private headers() {
    return new HttpHeaders({ Authorization: `Bearer ${this.auth.getToken()}` });
  }

  ngOnInit(): void {
    this.loadAll();
  }

  loadAll(): void {
    const headers = this.headers();
    this.http.get<AdminDashboard>('/admin/dashboard', { headers }).subscribe({
      next: res => {
        this.ok = !!res.ok;
        this.dash = res;
        this.loading = false;
        this.http.get<{ items: any[] }>('/admin/payouts', { headers }).subscribe({
          next: p => { this.payouts = p.items || []; this.cdr.detectChanges(); },
          error: () => this.cdr.detectChanges(),
        });
        this.http.get<{ items: any[] }>('/admin/game-claims?status=pending', { headers }).subscribe({
          next: c => { this.claims = c.items || []; this.cdr.detectChanges(); },
          error: () => { this.claims = []; this.cdr.detectChanges(); },
        });
        this.http.get<{ items: any[]; fraud_events: any[] }>('/admin/finance/audit?limit=30', { headers }).subscribe({
          next: a => {
            this.auditItems = a.items || [];
            this.fraudEvents = a.fraud_events || [];
            this.cdr.detectChanges();
          },
          error: () => this.cdr.detectChanges(),
        });
        this.cdr.detectChanges();
      },
      error: err => {
        this.error = err?.error?.detail || 'Acceso denegado';
        this.loading = false;
        this.cdr.detectChanges();
      },
    });
  }

  decideClaim(partnerGameId: string, approve: boolean): void {
    this.claimBusy = true;
    this.claimErr = '';
    this.claimMsg = '';
    const path = approve ? 'approve' : 'reject';
    this.http.post(`/admin/game-claims/${partnerGameId}/${path}`, {}, { headers: this.headers() }).subscribe({
      next: (res: any) => {
        this.claimBusy = false;
        this.claimMsg = res.message || (approve ? 'Aprobado' : 'Rechazado');
        this.loadAll();
      },
      error: err => {
        this.claimBusy = false;
        this.claimErr = err?.error?.detail || 'No se pudo actualizar el claim';
        this.cdr.detectChanges();
      },
    });
  }

  prefillPayout(p: AdminPartner): void {
    this.payoutPartnerId = p.partner_id;
    this.payoutAmount = Math.round((p.publisher_net || 0) * 100) / 100;
    this.payoutReference = '';
    this.payoutMsg = '';
    this.payoutErr = '';
  }

  submitPayout(): void {
    if (!this.payoutPartnerId || !this.payoutAmount || this.payoutAmount <= 0) {
      this.payoutErr = 'Elige partner y monto válido';
      return;
    }
    this.payoutBusy = true;
    this.payoutErr = '';
    this.payoutMsg = '';
    this.http.post('/admin/payouts', {
      partner_id: this.payoutPartnerId,
      amount: this.payoutAmount,
      method: this.payoutMethod,
      reference: this.payoutReference,
      notes: 'Admin liquidación',
    }, { headers: this.headers() }).subscribe({
      next: (res: any) => {
        this.payoutBusy = false;
        this.payoutMsg = res.message || 'Payout registrado';
        this.payoutAmount = null;
        this.payoutReference = '';
        this.loadAll();
      },
      error: err => {
        this.payoutBusy = false;
        this.payoutErr = err?.error?.detail || 'No se pudo pagar';
        this.cdr.detectChanges();
      },
    });
  }
}
