import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatIconModule } from '@angular/material/icon';
import { WalletService, WalletTx } from '../../services/wallet.service';

@Component({
  selector: 'app-account-transactions',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  templateUrl: './account-transactions.component.html',
  styleUrl: './account-transactions.component.scss',
})
export class AccountTransactionsComponent implements OnInit {
  private walletSvc = inject(WalletService);
  private cdr = inject(ChangeDetectorRef);

  txs: WalletTx[] = [];
  loading = true;
  expandedId: string | null = null;

  ngOnInit(): void {
    this.walletSvc.getTransactions().subscribe({
      next: t => {
        this.txs = t;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.txs = [];
        this.loading = false;
        this.cdr.detectChanges();
      },
    });
  }

  toggle(txId: string): void {
    this.expandedId = this.expandedId === txId ? null : txId;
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

  txSummary(t: WalletTx): string {
    if (t.tx_type === 'topup') return 'Recarga simulada a la cartera GameMetrics';
    if (t.tx_type === 'purchase') return 'Compra en la tienda con saldo de cartera';
    if (t.tx_type === 'refund') return 'Reembolso acreditado a tu cartera';
    return 'Movimiento registrado en el ledger de cartera';
  }
}
