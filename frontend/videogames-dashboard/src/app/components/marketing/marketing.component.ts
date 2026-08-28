import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule, CurrencyPipe, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { DiscountConfig, DiscountProposal, DiscountService } from '../../services/discount.service';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-marketing',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, MatIconModule, CurrencyPipe, DatePipe],
  templateUrl: './marketing.component.html',
  styleUrl: './marketing.component.scss',
})
export class MarketingComponent implements OnInit {
  private discountSvc = inject(DiscountService);
  private cdr = inject(ChangeDetectorRef);
  auth = inject(AuthService);

  config: DiscountConfig | null = null;
  mine: DiscountProposal[] = [];
  loading = true;
  saving = false;
  error = '';
  success = '';

  form = {
    coupon_code: '',
    discount_type: 'pct',
    discount_value: 10,
    max_uses: 100,
    valid_from: '',
    valid_until: '',
    product_scope: '',
    is_launch_discount: false,
  };

  ngOnInit(): void {
    this.discountSvc.getConfig().subscribe({
      next: cfg => {
        this.config = cfg;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: () => { this.loading = false; this.cdr.markForCheck(); },
    });
    this.loadMine();
  }

  loadMine(): void {
    this.discountSvc.getMine().subscribe({
      next: res => { this.mine = res.items; this.cdr.markForCheck(); },
    });
  }

  get limitsHint(): string {
    if (!this.config) return '';
    return `Mín: ${this.config.min_discount_pct}% · Máx: ${this.config.max_discount_pct}% · Lanzamiento máx: ${this.config.max_launch_discount_pct}% · Piso: $${this.config.price_floor}`;
  }

  submit(): void {
    this.error = '';
    this.success = '';
    const from = this.form.valid_from ? new Date(this.form.valid_from).getTime() : Date.now();
    const until = this.form.valid_until ? new Date(this.form.valid_until).getTime() : 0;
    if (!until) {
      this.error = 'La fecha de fin es obligatoria';
      return;
    }
    this.saving = true;
    this.discountSvc.propose({
      coupon_code: this.form.coupon_code.toUpperCase(),
      discount_type: this.form.discount_type,
      discount_value: Number(this.form.discount_value),
      max_uses: Number(this.form.max_uses),
      valid_from: from,
      valid_until: until,
      product_scope: this.form.product_scope,
      is_launch_discount: this.form.is_launch_discount,
    }).subscribe({
      next: res => {
        this.saving = false;
        this.success = `Propuesta enviada — estado: ${res.discount.status}`;
        this.loadMine();
        this.cdr.markForCheck();
      },
      error: err => {
        this.saving = false;
        this.error = err.error?.detail || err.message || 'Error al proponer descuento';
        this.cdr.markForCheck();
      },
    });
  }

  statusLabel(status: string): string {
    const map: Record<string, string> = {
      draft: 'Borrador',
      pending_approval: 'Pendiente',
      approved: 'Aprobado',
      active: 'Activo',
      rejected: 'Rechazado',
      expired: 'Expirado',
      exhausted: 'Agotado',
    };
    return map[status] || status;
  }
}
