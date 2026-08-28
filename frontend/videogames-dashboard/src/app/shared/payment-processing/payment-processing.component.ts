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
      <div class="spinner" aria-hidden="true"></div>
      <h2>{{ title }}</h2>
      <p class="sub">{{ subtitle }}</p>
      <ul class="phases">
        <li [class.done]="phaseIndex > 0" [class.active]="phaseIndex === 0">
          <mat-icon class="gm-icon-sm">{{ phaseIndex > 0 ? 'check_circle' : 'hourglass_empty' }}</mat-icon>
          Validando tarjeta
        </li>
        <li [class.done]="phaseIndex > 1" [class.active]="phaseIndex === 1">
          <mat-icon class="gm-icon-sm">{{ phaseIndex > 1 ? 'check_circle' : 'hourglass_empty' }}</mat-icon>
          Contactando pasarela
        </li>
        <li [class.done]="phaseIndex > 2" [class.active]="phaseIndex === 2">
          <mat-icon class="gm-icon-sm">{{ phaseIndex > 2 ? 'check_circle' : 'hourglass_empty' }}</mat-icon>
          {{ confirmLabel }}
        </li>
      </ul>
    </div>
  `,
  styles: [`
    .proc {
      text-align: center;
      padding: 28px 16px 12px;
      color: #c7d5e0;
    }
    h2 {
      margin: 16px 0 6px;
      color: #fff;
      font-size: 1.25rem;
    }
    .sub {
      margin: 0 0 18px;
      color: #8f98a0;
      font-size: 0.9rem;
    }
    .spinner {
      width: 48px;
      height: 48px;
      margin: 0 auto;
      border-radius: 50%;
      border: 3px solid rgba(99, 102, 241, 0.25);
      border-top-color: #06b6d4;
      animation: spin 0.9s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .phases {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 10px;
      max-width: 280px;
      margin-inline: auto;
      text-align: left;
    }
    li {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.88rem;
      color: #8f98a0;
      opacity: 0.65;
      transition: opacity 0.2s, color 0.2s;
    }
    li.active { opacity: 1; color: #fff; }
    li.done { opacity: 1; color: #67e8f9; }
    li mat-icon { font-size: 18px; width: 18px; height: 18px; }
  `],
})
export class PaymentProcessingComponent {
  @Input() title = 'Procesando pago...';
  @Input() subtitle = 'Esto puede tardar unos segundos';
  @Input() confirmLabel = 'Confirmando';
  @Input() phase: ProcessPhase = 'validating';

  get phaseIndex(): number {
    if (this.phase === 'gateway') return 1;
    if (this.phase === 'confirming') return 2;
    return 0;
  }
}
