import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { CartService, Cart } from '../../services/cart.service';
import { LocaleService } from '../../services/locale.service';
import { GameCoverComponent } from '../../shared/game-cover/game-cover.component';

@Component({
  selector: 'app-cart',
  standalone: true,
  imports: [CommonModule, MatIconModule, GameCoverComponent],
  templateUrl: './cart.component.html',
  styleUrl: './cart.component.scss',
})
export class CartComponent implements OnInit {
  private cartSvc = inject(CartService);
  private localeSvc = inject(LocaleService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);

  cart: Cart | null = null;
  loading = true;
  message = '';
  billingCountry = '';

  ngOnInit(): void {
    this.localeSvc.myLocale$.subscribe(loc => {
      this.billingCountry = loc.name || loc.country_name || '';
      this.cdr.detectChanges();
    });
    this.localeSvc.refresh();
    this.loadCart();
  }

  loadCart(): void {
    this.loading = true;
    this.cartSvc.getCart().subscribe({
      next: c => {
        this.cart = c;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.loading = false;
        this.cdr.detectChanges();
      },
    });
  }

  get finalTotal(): number {
    if (!this.cart) return 0;
    return this.cart.total_with_tax ?? this.cart.total;
  }

  get taxesIncluded(): boolean {
    return (this.cart?.tax_rate_pct ?? 0) === 0 && (this.cart?.tax_amount ?? 0) === 0;
  }

  remove(productId: string): void {
    this.cartSvc.removeItem(productId).subscribe({
      next: () => this.loadCart(),
      error: err => {
        this.message = err?.error?.detail || 'No se pudo quitar el artículo';
        this.cdr.detectChanges();
      },
    });
  }

  checkout(): void {
    this.router.navigate(['/payment']);
  }

  money(n: number): string {
    const cur = this.cart?.currency || 'USD';
    try {
      return new Intl.NumberFormat('es-MX', { style: 'currency', currency: cur }).format(n);
    } catch {
      return `${cur} ${n.toFixed(2)}`;
    }
  }

  goStore(): void {
    this.router.navigate(['/store']);
  }
}
