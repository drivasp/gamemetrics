import { Component, OnDestroy, OnInit, Input, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';
import { WalletService, WalletTx } from '../../services/wallet.service';
import { SimulatedCardFormComponent } from '../../shared/simulated-card/simulated-card-form.component';
import {
  PaymentProcessingComponent,
  ProcessPhase,
} from '../../shared/payment-processing/payment-processing.component';
import {
  CardSimulationResult,
  amountError,
  parseAmount,
  sanitizeAmountInput,
} from '../../shared/simulated-card/card-validators';

type WalletStep = 'amount' | 'card' | 'processing' | 'success' | 'error';

@Component({
  selector: 'app-wallet',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    RouterLink,
    MatIconModule,
    SimulatedCardFormComponent,
    PaymentProcessingComponent,
  ],
  templateUrl: './wallet.component.html',
  styleUrl: './wallet.component.scss',
})
export class WalletComponent implements OnInit, OnDestroy {
  @Input() embedded = false;

  private walletSvc = inject(WalletService);
  private cdr = inject(ChangeDetectorRef);

  balance = 0;
  txs: WalletTx[] = [];
  loading = true;

  step: WalletStep = 'amount';
  presets = [5, 10, 20, 50, 100];
  amountInput = '20';
  amountErrorMsg = '';
  selectedAmount = 20;

  processPhase: ProcessPhase = 'validating';
  message = '';
  error = '';
  addedAmount = 0;

  private timers: ReturnType<typeof setTimeout>[] = [];

  ngOnInit(): void {
    this.reload();
  }

  ngOnDestroy(): void {
    this.clearTimers();
  }

  reload(): void {
    this.loading = true;
    this.walletSvc.getWallet().subscribe({
      next: w => {
        this.balance = w.balance;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.loading = false;
        this.cdr.detectChanges();
      },
    });
    this.loadHistory();
  }

  loadHistory(): void {
    this.walletSvc.getTransactions().subscribe({
      next: t => {
        this.txs = t;
        this.cdr.detectChanges();
      },
      error: () => {
        this.txs = [];
        this.cdr.detectChanges();
      },
    });
  }

  pickPreset(p: number): void {
    this.amountInput = String(p);
    this.amountErrorMsg = '';
    this.selectedAmount = p;
  }

  onAmountKeydown(ev: KeyboardEvent): void {
    if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
    const allow = [
      'Backspace',
      'Delete',
      'Tab',
      'ArrowLeft',
      'ArrowRight',
      'Home',
      'End',
    ];
    if (allow.includes(ev.key)) return;
    if (ev.key === '.' || ev.key === ',') {
      const cur = this.amountInput || '';
      if (cur.includes('.')) {
        ev.preventDefault();
      }
      return;
    }
    if (!/^\d$/.test(ev.key)) {
      ev.preventDefault();
    }
  }

  onAmountInput(ev: Event): void {
    const el = ev.target as HTMLInputElement;
    const cleaned = sanitizeAmountInput(el.value.replace(',', '.'));
    this.amountInput = cleaned;
    el.value = cleaned;
    this.amountErrorMsg = amountError(cleaned) || '';
    const n = parseAmount(cleaned);
    if (n != null) this.selectedAmount = n;
  }

  get amountContinueDisabled(): boolean {
    return !!amountError(this.amountInput);
  }

  get stepIndex(): number {
    if (this.step === 'amount') return 0;
    if (this.step === 'card') return 1;
    if (this.step === 'processing') return 2;
    return 3;
  }

  money(n: number): string {
    try {
      return new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'USD' }).format(n);
    } catch {
      return `$${n.toFixed(2)}`;
    }
  }

  continueToCard(): void {
    const err = amountError(this.amountInput);
    if (err) {
      this.amountErrorMsg = err;
      return;
    }
    const n = parseAmount(this.amountInput);
    if (n == null) return;
    this.selectedAmount = n;
    this.step = 'card';
    this.error = '';
    this.message = '';
  }

  backToAmount(): void {
    this.clearTimers();
    this.step = 'amount';
    this.error = '';
  }

  onCardPay(result: CardSimulationResult): void {
    if (result === 'invalid') {
      this.error = 'Número de tarjeta inválido. Revisa los datos.';
      return;
    }
    if (result === 'decline') {
      this.step = 'error';
      this.error = 'Tu banco rechazó el pago. Prueba otra tarjeta.';
      return;
    }
    this.startProcessingAndTopUp();
  }

  private startProcessingAndTopUp(): void {
    this.step = 'processing';
    this.processPhase = 'validating';
    this.error = '';
    this.clearTimers();

    this.timers.push(
      setTimeout(() => {
        this.processPhase = 'gateway';
        this.cdr.detectChanges();
      }, 800),
    );
    this.timers.push(
      setTimeout(() => {
        this.processPhase = 'confirming';
        this.cdr.detectChanges();
      }, 1600),
    );
    this.timers.push(
      setTimeout(() => this.callRealTopUp(), 2400),
    );
  }

  private callRealTopUp(): void {
    this.walletSvc.topUp(this.selectedAmount).subscribe({
      next: res => {
        this.balance = res.balance;
        this.addedAmount = this.selectedAmount;
        this.message = res.message || `Se añadieron $${this.selectedAmount.toFixed(2)} a tu cartera`;
        this.step = 'success';
        this.cdr.detectChanges();
        this.pollHistory(0);
      },
      error: err => {
        this.step = 'error';
        this.error = err?.error?.detail || 'No se pudo acreditar el saldo';
        this.cdr.detectChanges();
      },
    });
  }

  resetFlow(): void {
    this.clearTimers();
    this.step = 'amount';
    this.error = '';
    this.message = '';
    this.processPhase = 'validating';
  }

  private pollHistory(attempt: number): void {
    this.walletSvc.getTransactions().subscribe({
      next: t => {
        this.txs = t;
        this.cdr.detectChanges();
        if (t.length === 0 && attempt < 5) {
          this.timers.push(setTimeout(() => this.pollHistory(attempt + 1), 1500));
        }
      },
    });
    this.walletSvc.getWallet().subscribe({
      next: w => {
        if (w.balance > this.balance) {
          this.balance = w.balance;
          this.cdr.detectChanges();
        }
      },
    });
  }

  private clearTimers(): void {
    for (const t of this.timers) clearTimeout(t);
    this.timers = [];
  }

  txLabel(t: WalletTx): string {
    const map: Record<string, string> = {
      topup: 'Recarga',
      purchase: 'Compra',
      refund: 'Reembolso',
      credit: 'Crédito',
      debit: 'Débito',
    };
    return map[t.tx_type] || t.tx_type;
  }

  isCredit(t: WalletTx): boolean {
    return ['topup', 'refund', 'credit'].includes(t.tx_type);
  }
}
