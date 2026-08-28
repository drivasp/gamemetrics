import { Component, OnDestroy, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { CartService, Cart } from '../../services/cart.service';
import { GameCoverComponent } from '../../shared/game-cover/game-cover.component';
import { LibraryService, CheckoutResult } from '../../services/library.service';
import { WalletService } from '../../services/wallet.service';
import { EventsService } from '../../services/events.service';
import { AuthService } from '../../services/auth.service';
import { LocaleService } from '../../services/locale.service';
import { SimulatedCardFormComponent } from '../../shared/simulated-card/simulated-card-form.component';
import {
  PaymentProcessingComponent,
  ProcessPhase,
} from '../../shared/payment-processing/payment-processing.component';
import { CardSimulationResult } from '../../shared/simulated-card/card-validators';

type PayStep = 'methods' | 'wallet_confirm' | 'card' | 'processing' | 'done';
type PayMethod = 'wallet' | 'card' | 'sandbox' | 'stripe';

@Component({
  selector: 'app-payment',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    RouterLink,
    MatIconModule,
    GameCoverComponent,
    SimulatedCardFormComponent,
    PaymentProcessingComponent,
  ],
  templateUrl: './payment.component.html',
  styleUrl: './payment.component.scss',
})
export class PaymentComponent implements OnInit, OnDestroy {
  private cartSvc = inject(CartService);
  private librarySvc = inject(LibraryService);
  private walletSvc = inject(WalletService);
  private events = inject(EventsService);
  private auth = inject(AuthService);
  private localeSvc = inject(LocaleService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);

  cart: Cart | null = null;
  walletBalance = 0;
  loading = true;
  paying = false;
  message = '';
  error = '';
  billingCountry = '';

  couponCode = '';
  couponApplied = 0;
  couponMessage = '';
  couponError = '';
  couponOpen = false;

  paymentMethod: PayMethod = 'card';
  step: PayStep = 'methods';
  processPhase: ProcessPhase = 'validating';

  private cartReady = false;
  private walletReady = false;
  private timers: ReturnType<typeof setTimeout>[] = [];
  private pendingMethod: 'wallet' | 'sandbox' | null = null;

  ngOnInit(): void {
    this.events.track('checkout_view');
    this.localeSvc.myLocale$.subscribe(loc => {
      this.billingCountry = loc.name || loc.country_name || loc.country_code || '';
      this.cdr.detectChanges();
    });
    this.localeSvc.refresh();

    this.walletSvc.getWallet().subscribe({
      next: w => {
        this.walletBalance = w.balance;
        this.walletReady = true;
        this.finishLoad();
      },
      error: () => {
        this.walletBalance = 0;
        this.walletReady = true;
        this.finishLoad();
      },
    });
    this.cartSvc.getCart().subscribe({
      next: c => {
        this.cart = c;
        this.cartReady = true;
        if (!c.items.length) {
          this.router.navigate(['/my-cart']);
          return;
        }
        this.finishLoad();
      },
      error: () => {
        this.loading = false;
        this.router.navigate(['/my-cart']);
      },
    });
  }

  ngOnDestroy(): void {
    this.clearTimers();
  }

  get isAdmin(): boolean {
    return this.auth.isAdmin();
  }

  get currency(): string {
    return this.cart?.currency || 'USD';
  }

  /** Precio de lista antes de ofertas de tienda. */
  get subtotal(): number {
    if (!this.cart) return 0;
    return this.cart.subtotal > 0 ? this.cart.subtotal : this.cart.total;
  }

  get storeDiscount(): number {
    return this.cart?.discount_total ?? 0;
  }

  /** Subtotal tras ofertas de tienda (antes de cupón e impuestos). */
  get afterStoreDiscount(): number {
    return this.cart?.total ?? 0;
  }

  get taxable(): number {
    return Math.max(0, Math.round((this.afterStoreDiscount - this.couponApplied) * 100) / 100);
  }

  get taxRate(): number {
    return this.cart?.tax_rate_pct ?? 0;
  }

  get taxAmount(): number {
    return Math.round(this.taxable * (this.taxRate / 100) * 100) / 100;
  }

  get finalTotal(): number {
    return Math.round((this.taxable + this.taxAmount) * 100) / 100;
  }

  get taxesIncluded(): boolean {
    return this.taxRate === 0;
  }

  get walletAllowed(): boolean {
    return this.currency === 'USD';
  }

  get walletCanPay(): boolean {
    return this.walletAllowed
      && (this.finalTotal <= 0 || this.walletBalance + 0.001 >= this.finalTotal);
  }

  get walletMissing(): number {
    return Math.max(0, Math.round((this.finalTotal - this.walletBalance) * 100) / 100);
  }

  get walletRemaining(): number {
    return Math.max(0, Math.round((this.walletBalance - this.finalTotal) * 100) / 100);
  }

  get payDisabled(): boolean {
    if (this.paying || this.step === 'processing') return true;
    if (this.paymentMethod === 'wallet' && !this.walletCanPay) return true;
    return false;
  }

  money(n: number): string {
    try {
      return new Intl.NumberFormat('es-MX', {
        style: 'currency',
        currency: this.currency,
      }).format(n);
    } catch {
      return `${this.currency} ${n.toFixed(2)}`;
    }
  }

  selectMethod(method: PayMethod): void {
    if (method === 'wallet' && !this.walletCanPay) return;
    this.paymentMethod = method;
    this.error = '';
  }

  toggleCoupon(): void {
    this.couponOpen = !this.couponOpen;
  }

  private finishLoad(): void {
    if (!this.cartReady || !this.walletReady) return;
    this.loading = false;
    this.syncPaymentMethod();
    this.cdr.detectChanges();
  }

  syncPaymentMethod(): void {
    if (this.walletCanPay) {
      this.paymentMethod = 'wallet';
    } else {
      this.paymentMethod = 'card';
    }
  }

  applyCoupon(): void {
    if (!this.cart || !this.couponCode.trim()) return;
    this.couponError = '';
    this.couponMessage = '';
    this.librarySvc.validateCoupon(this.couponCode.trim(), this.cart.total).subscribe({
      next: res => {
        this.couponApplied = res.discount_applied;
        this.couponCode = res.code;
        this.couponMessage = res.message;
        this.syncPaymentMethod();
        this.cdr.detectChanges();
      },
      error: err => {
        this.couponApplied = 0;
        this.couponError = err?.error?.detail || 'Código no válido';
        this.syncPaymentMethod();
        this.cdr.detectChanges();
      },
    });
  }

  clearCoupon(): void {
    this.couponCode = '';
    this.couponApplied = 0;
    this.couponMessage = '';
    this.couponError = '';
    this.syncPaymentMethod();
  }

  startPay(): void {
    if (!this.cart || this.payDisabled) return;
    this.error = '';
    this.message = '';

    if (this.paymentMethod === 'wallet') {
      if (!this.walletCanPay) {
        this.error = `Saldo insuficiente. Necesitas ${this.money(this.walletMissing)} más.`;
        return;
      }
      this.step = 'wallet_confirm';
      return;
    }

    if (this.paymentMethod === 'card') {
      this.step = 'card';
      return;
    }

    this.runCheckout(this.paymentMethod);
  }

  cancelConfirm(): void {
    this.goToMethods();
  }

  confirmWalletPay(): void {
    this.runSimulatedProcess('wallet');
  }

  onCardPay(result: CardSimulationResult): void {
    if (result === 'invalid') {
      this.error = 'Revisa los datos de la tarjeta e inténtalo de nuevo.';
      return;
    }
    if (result === 'decline') {
      this.error = 'Tu banco rechazó el pago. Prueba otra tarjeta o usa tu cartera.';
      this.goToMethods();
      return;
    }
    this.runSimulatedProcess('sandbox');
  }

  private runSimulatedProcess(method: 'wallet' | 'sandbox'): void {
    this.pendingMethod = method;
    this.step = 'processing';
    this.processPhase = 'validating';
    this.paying = true;
    this.clearTimers();

    this.timers.push(
      setTimeout(() => {
        this.processPhase = 'gateway';
        this.cdr.detectChanges();
      }, 700),
    );
    this.timers.push(
      setTimeout(() => {
        this.processPhase = 'confirming';
        this.cdr.detectChanges();
      }, 1400),
    );
    this.timers.push(
      setTimeout(() => {
        if (this.pendingMethod) this.runCheckout(this.pendingMethod);
      }, 2200),
    );
  }

  private runCheckout(method: 'wallet' | 'sandbox' | 'stripe'): void {
    if (!this.cart) return;
    this.paying = true;
    this.error = '';
    this.events.track('checkout_pay', undefined, { method, total: this.finalTotal });

    this.librarySvc.checkout({
      coupon_code: this.couponApplied > 0 ? this.couponCode : null,
      payment_method: method,
    }).subscribe({
      next: (res: CheckoutResult) => {
        if (res.checkout_url) {
          window.location.href = res.checkout_url;
          return;
        }
        this.message = res.message;
        this.paying = false;
        this.step = 'done';
        if (res.wallet_balance != null) this.walletBalance = res.wallet_balance;
        this.walletSvc.refresh();
        this.cartSvc.resetCount();
        this.cartSvc.notifyChanged();
        this.cdr.detectChanges();
        this.timers.push(
          setTimeout(() => this.router.navigate(['/my-library'], { queryParams: { paid: 1 } }), 1600),
        );
      },
      error: err => {
        this.paying = false;
        this.step = 'methods';
        const detail = err?.error?.detail;
        this.error = typeof detail === 'string'
          ? detail
          : (detail?.message || 'No se pudo procesar el pago. Inténtalo de nuevo.');
        this.cdr.detectChanges();
      },
    });
  }

  payLabel(): string {
    if (this.paying || this.step === 'processing') return 'Procesando...';
    return `Pagar ${this.money(this.finalTotal)}`;
  }

  get backLabel(): string {
    if (this.step === 'card' || this.step === 'wallet_confirm') {
      return 'Volver a métodos de pago';
    }
    return 'Volver al carrito';
  }

  get canGoBack(): boolean {
    return this.step !== 'processing';
  }

  goToMethods(): void {
    this.clearTimers();
    this.step = 'methods';
    this.error = '';
    this.paying = false;
    this.pendingMethod = null;
    this.cdr.detectChanges();
  }

  back(): void {
    if (this.step === 'processing') return;
    if (this.step === 'card' || this.step === 'wallet_confirm') {
      this.goToMethods();
      return;
    }
    if (this.step === 'done') {
      this.router.navigate(['/my-library']);
      return;
    }
    this.router.navigate(['/my-cart']);
  }

  private clearTimers(): void {
    for (const t of this.timers) clearTimeout(t);
    this.timers = [];
  }
}
