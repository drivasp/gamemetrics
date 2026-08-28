import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { TranslatePipe } from '@ngx-translate/core';
import { Subject } from 'rxjs';
import { debounceTime, distinctUntilChanged, switchMap } from 'rxjs/operators';
import { CouponSummary, DiscountConfig, DiscountService } from '../../services/discount.service';
import { StoreService, StoreGame } from '../../services/store.service';
import { AuthService } from '../../services/auth.service';

interface ProductPick { id: string; name: string; }

@Component({
  selector: 'app-coupons-admin',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, MatIconModule, TranslatePipe],
  templateUrl: './coupons-admin.component.html',
  styleUrl: './coupons-admin.component.scss',
})
export class CouponsAdminComponent implements OnInit {
  private svc = inject(DiscountService);
  private store = inject(StoreService);
  private cdr = inject(ChangeDetectorRef);
  auth = inject(AuthService);

  genres: string[] = [];
  platforms: string[] = [];

  scopeType: 'all' | 'genre' | 'platform' | 'products' = 'all';
  scopeGenre = '';
  scopePlatform = '';
  selectedProducts: ProductPick[] = [];
  audienceType: 'public' | 'new_users' | 'assigned' = 'public';
  scopeCount: number | null = null;

  productQuery = '';
  productResults: ProductPick[] = [];
  searching = false;
  private productSearch$ = new Subject<string>();

  assignFor = '';
  assignRef = '';
  assignBusy = false;

  coupons: CouponSummary[] = [];
  config: DiscountConfig | null = null;
  loading = true;
  error = '';
  statusFilter = '';
  actionMsg = '';
  actionErr = '';
  busyCode = '';
  confirmDeleteCode = '';

  readonly filters = ['', 'active', 'pending_approval', 'expired', 'inactive', 'rejected'];

  showCreate = false;
  saving = false;
  createErr = '';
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
    this.load();
    this.svc.getConfig().subscribe({
      next: cfg => { this.config = cfg; this.cdr.markForCheck(); },
      error: () => {},
    });
    this.store.getFilters().subscribe({
      next: f => { this.genres = f.genres || []; this.platforms = f.platforms || []; this.cdr.markForCheck(); },
      error: () => {},
    });
    this.productSearch$.pipe(
      debounceTime(250),
      distinctUntilChanged(),
      switchMap(q => {
        this.searching = true;
        this.cdr.markForCheck();
        return this.store.getStoreGames({ search: q, size: 8 });
      }),
    ).subscribe({
      next: page => {
        this.productResults = (page.games || []).map((g: StoreGame) => ({ id: g.id || g.product_id, name: g.name }));
        this.searching = false;
        this.cdr.markForCheck();
      },
      error: () => { this.searching = false; this.cdr.markForCheck(); },
    });
  }

  onProductQuery(q: string): void {
    this.productQuery = q;
    if (q && q.trim().length >= 2) {
      this.productSearch$.next(q.trim());
    } else {
      this.productResults = [];
    }
  }

  addProduct(p: ProductPick): void {
    if (!this.selectedProducts.some(x => x.id === p.id)) {
      this.selectedProducts.push(p);
      this.refreshScopeCount();
    }
    this.productQuery = '';
    this.productResults = [];
  }

  removeProduct(id: string): void {
    this.selectedProducts = this.selectedProducts.filter(p => p.id !== id);
    this.refreshScopeCount();
  }

  private scopeValue(): string {
    if (this.scopeType === 'genre') return this.scopeGenre;
    if (this.scopeType === 'platform') return this.scopePlatform;
    if (this.scopeType === 'products') return this.selectedProducts.map(p => p.id).join(',');
    return '';
  }

  onScopeChange(): void {
    this.refreshScopeCount();
  }

  refreshScopeCount(): void {
    const sv = this.scopeValue();
    if (this.scopeType !== 'all' && !sv) { this.scopeCount = null; return; }
    this.svc.scopePreview(this.scopeType, sv).subscribe({
      next: r => { this.scopeCount = r.count; this.cdr.markForCheck(); },
      error: () => { this.scopeCount = null; this.cdr.markForCheck(); },
    });
  }

  load(): void {
    this.loading = true;
    this.error = '';
    this.svc.getAll(this.statusFilter || undefined).subscribe({
      next: res => { this.coupons = res.items || []; this.loading = false; this.cdr.markForCheck(); },
      error: err => {
        this.error = err?.error?.detail || 'No se pudieron cargar los cupones';
        this.loading = false;
        this.cdr.markForCheck();
      },
    });
  }

  setFilter(s: string): void {
    this.statusFilter = s;
    this.load();
  }

  get activeCount(): number {
    return this.coupons.filter(c => c.effective_status === 'active' || c.effective_status === 'approved').length;
  }
  get totalCount(): number { return this.coupons.length; }
  get totalUses(): number { return this.coupons.reduce((s, c) => s + (c.uses_count || 0), 0); }
  get totalSavings(): number { return this.coupons.reduce((s, c) => s + (c.savings || 0), 0); }

  valueLabel(c: CouponSummary): string {
    return c.discount_type === 'pct' ? `-${c.discount_value}%` : `-$${c.discount_value.toFixed(2)}`;
  }

  usesLabel(c: CouponSummary): string {
    return c.max_uses > 0 ? `${c.uses_count} / ${c.max_uses}` : `${c.uses_count}`;
  }

  scopeLabel(c: CouponSummary): string {
    const st = c.scope_type || 'all';
    if (st === 'all') return 'Todo el catálogo';
    if (st === 'genre') return `Género: ${c.scope_value}`;
    if (st === 'platform') return `Plataforma: ${c.scope_value}`;
    const n = (c.scope_value || '').split(',').filter(x => x.trim()).length;
    return n === 1 ? '1 producto' : `${n} productos`;
  }

  audienceKey(c: CouponSummary): string {
    const a = (c.audience_type || 'public').toUpperCase();
    return 'COUPONS_ADMIN.AUD_' + a;
  }

  canManage(): boolean { return this.auth.hasPermission('discount.approve'); }
  canPropose(): boolean { return this.auth.hasPermission('discount.propose'); }

  openAssign(c: CouponSummary): void {
    this.assignFor = this.assignFor === c.coupon_code ? '' : c.coupon_code;
    this.assignRef = '';
    this.actionErr = ''; this.actionMsg = '';
  }

  submitAssign(c: CouponSummary): void {
    if (!this.assignRef.trim()) { return; }
    this.assignBusy = true;
    this.actionErr = ''; this.actionMsg = '';
    this.svc.assign(c.coupon_code, this.assignRef.trim()).subscribe({
      next: res => {
        this.assignBusy = false;
        this.assignRef = '';
        this.assignFor = '';
        this.actionMsg = res.assignment?.already
          ? `Esa cuenta ya tenía ${c.coupon_code}`
          : `${c.coupon_code} asignado a ${res.assignment?.label || 'la cuenta'}`;
        this.load();
        this.cdr.markForCheck();
      },
      error: err => {
        this.assignBusy = false;
        this.actionErr = err?.error?.detail || 'No se pudo asignar';
        this.cdr.markForCheck();
      },
    });
  }

  openCreate(): void {
    this.showCreate = true;
    this.createErr = '';
    this.form = {
      coupon_code: '', discount_type: 'pct', discount_value: 10, max_uses: 100,
      valid_from: '', valid_until: '', product_scope: '', is_launch_discount: false,
    };
    this.scopeType = 'all';
    this.scopeGenre = '';
    this.scopePlatform = '';
    this.selectedProducts = [];
    this.audienceType = 'public';
    this.scopeCount = null;
    this.productQuery = '';
    this.productResults = [];
    this.refreshScopeCount();
  }
  closeCreate(): void { this.showCreate = false; }

  submitCreate(): void {
    this.createErr = '';
    const until = this.form.valid_until ? new Date(this.form.valid_until).getTime() : 0;
    if (!until) { this.createErr = 'La fecha de fin es obligatoria'; return; }
    const from = this.form.valid_from ? new Date(this.form.valid_from).getTime() : Date.now();
    const sv = this.scopeValue();
    if (this.scopeType === 'products' && !this.selectedProducts.length) { this.createErr = 'Selecciona al menos un producto'; return; }
    if (this.scopeType === 'genre' && !this.scopeGenre) { this.createErr = 'Elige un género'; return; }
    if (this.scopeType === 'platform' && !this.scopePlatform) { this.createErr = 'Elige una plataforma'; return; }
    this.saving = true;
    this.svc.propose({
      coupon_code: this.form.coupon_code.toUpperCase(),
      discount_type: this.form.discount_type,
      discount_value: Number(this.form.discount_value),
      max_uses: Number(this.form.max_uses),
      valid_from: from,
      valid_until: until,
      product_scope: '',
      scope_type: this.scopeType,
      scope_value: sv,
      audience_type: this.audienceType,
      is_launch_discount: this.form.is_launch_discount,
    }).subscribe({
      next: () => {
        this.saving = false;
        this.showCreate = false;
        this.actionMsg = `Cupón ${this.form.coupon_code.toUpperCase()} creado`;
        this.load();
        this.cdr.markForCheck();
      },
      error: err => {
        this.saving = false;
        this.createErr = err?.error?.detail || err?.message || 'Error al crear el cupón';
        this.cdr.markForCheck();
      },
    });
  }

  deactivate(c: CouponSummary): void {
    this.busyCode = c.coupon_code;
    this.actionErr = ''; this.actionMsg = '';
    this.svc.deactivate(c.coupon_code).subscribe({
      next: () => { this.busyCode = ''; this.actionMsg = `${c.coupon_code} desactivado`; this.load(); this.cdr.markForCheck(); },
      error: err => { this.busyCode = ''; this.actionErr = err?.error?.detail || 'No se pudo desactivar'; this.cdr.markForCheck(); },
    });
  }

  askDelete(c: CouponSummary): void { this.confirmDeleteCode = c.coupon_code; }
  cancelDelete(): void { this.confirmDeleteCode = ''; }

  confirmDelete(c: CouponSummary): void {
    this.busyCode = c.coupon_code;
    this.confirmDeleteCode = '';
    this.actionErr = ''; this.actionMsg = '';
    this.svc.remove(c.coupon_code).subscribe({
      next: () => { this.busyCode = ''; this.actionMsg = `${c.coupon_code} eliminado`; this.load(); this.cdr.markForCheck(); },
      error: err => { this.busyCode = ''; this.actionErr = err?.error?.detail || 'No se pudo eliminar'; this.cdr.markForCheck(); },
    });
  }

  trackByCode(_i: number, c: CouponSummary): string { return c.coupon_code; }
}
