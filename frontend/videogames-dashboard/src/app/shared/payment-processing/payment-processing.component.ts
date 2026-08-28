import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

export type ProcessPhase = 'validating' | 'gateway' | 'confirming';

@Component({
  selector: 'app-payment-processing',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  template: `
    <div class="proc" role="status" aria-live="polite">
      <div class="spinner-wrap">
        <div class="spinner" aria-hidden="true"></div>
        <mat-icon class="proc-icon">shield</mat-icon>
      </div>
      <h2>{{ title }}</h2>
      <p class="sub">{{ subtitle }}</p>
      <ul class="phases">
        <li [class.done]="phaseIndex > 0" [class.active]="phaseIndex === 0">
          <mat-icon class="gm-icon-sm">{{ phaseIndex > 0 ? 'check_circle' : 'sync' }}</mat-icon>
          Verificando datos
        </li>
        <li [class.done]="phaseIndex > 1" [class.active]="phaseIndex === 1">
          <mat-icon class="gm-icon-sm">{{ phaseIndex > 1 ? 'check_circle' : 'sync' }}</mat-icon>
          Autorizando con tu banco
        </li>
        <li [class.done]="phaseIndex > 2" [class.active]="phaseIndex === 2">
          <mat-icon class="gm-icon-sm">{{ phaseIndex > 2 ? 'check_circle' : 'sync' }}</mat-icon>
          {{ confirmLabel }}
        </li>
      </ul>
      <p class="wait-hint">No cierres esta ventana</p>
    </div>
  `,
  styles: [`
    .proc {
      text-align: center;
      padding: 24px 16px 12px;
      color: #c7d5e0;
    }
    h2 {
      margin: 20px 0 6px;
      color: #fff;
      font-size: 1.2rem;
      font-weight: 600;
    }
    .sub {
      margin: 0 0 22px;
      color: #8f98a0;
      font-size: 0.88rem;
    }
    .spinner-wrap {
      position: relative;
      width: 64px;
      height: 64px;
      margin: 0 auto;
    }
    .spinner {
      position: absolute;
      inset: 0;
      border-radius: 50%;
      border: 3px solid rgba(99, 102, 241, 0.2);
      border-top-color: #06b6d4;
      animation: spin 0.9s linear infinite;
    }
    .proc-icon {
      position: absolute;
      inset: 0;
      margin: auto;
      width: 28px;
      height: 28px;
      font-size: 28px;
      color: #6366f1;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .phases {
      list-style: none;
      margin: 0;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      max-width: 300px;
      margin-inline: auto;
      text-align: left;
      background: rgba(0, 0, 0, 0.2);
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.06);
    }
    li {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 0.86rem;
      color: #6b7280;
      transition: color 0.25s, opacity 0.25s;
    }
    li.active {
      color: #fff;
      font-weight: 500;
    }
    li.active mat-icon {
      color: #06b6d4;
      animation: pulse 1.2s ease infinite;
    }
    li.done { color: #34d399; }
    li mat-icon { font-size: 18px; width: 18px; height: 18px; flex-shrink: 0; }
    @keyframes pulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.5; }
    }
    .wait-hint {
      margin: 16px 0 0;
      font-size: 0.75rem;
      color: #6b7280;
    }
  `],
})
export class PaymentProcessingComponent {
  @Input() title = 'Procesando tu pago...';
  @Input() subtitle = 'Esto puede tardar unos segundos';
  @Input() confirmLabel = 'Confirmando compra';
  @Input() phase: ProcessPhase = 'validating';

  get phaseIndex(): number {
    if (this.phase === 'gateway') return 1;
    if (this.phase === 'confirming') return 2;
    return 0;
  }
}
