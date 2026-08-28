import { Component, OnInit, OnDestroy, inject, HostListener, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink, RouterLinkActive, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs/operators';
import { AuthService, User } from '../../services/auth.service';
import { CartService } from '../../services/cart.service';
import { WalletService } from '../../services/wallet.service';
import { GiftsService } from '../../services/gifts.service';
import { SocialService } from '../../services/social.service';
import { LocaleService, CountryLocale, UserLocale } from '../../services/locale.service';
import { LanguageService, AppLang } from '../../services/language.service';
import { MatIconModule } from '@angular/material/icon';
import { TranslatePipe } from '@ngx-translate/core';
import { ModalService } from '../../services/modal.service';
import { ThemeService } from '../../services/theme.service';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive, MatIconModule, TranslatePipe],
  templateUrl: './navbar.component.html',
})
export class NavbarComponent implements OnInit, OnDestroy {
  private auth = inject(AuthService);
  private cartSvc = inject(CartService);
  private walletSvc = inject(WalletService);
  private giftsSvc = inject(GiftsService);
  private social = inject(SocialService);
  private localeSvc = inject(LocaleService);
  private modal = inject(ModalService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);
  readonly themeSvc = inject(ThemeService);
  language = inject(LanguageService);

  user: User | null = null;
  dropdownOpen = false;
  notifOpen = false;
  regionOpen = false;
  langOpen = false;
  aboutOpen = false;
  megaMenuOpen = false;
  cartCount = 0;
  walletBalance = 0;
  giftPending = 0;
  notifUnread = 0;
  notifications: any[] = [];
  isStoreArea = false;
  countries: CountryLocale[] = [];
  locale: UserLocale | null = null;
  selectedCountry = 'US';
  private presenceTimer: ReturnType<typeof setInterval> | null = null;

  ngOnInit(): void {
    this.localeSvc.loadCountries();
    this.localeSvc.refresh();
    this.localeSvc.countriesList$.subscribe(list => {
      this.countries = list;
      this.cdr.detectChanges();
    });
    this.localeSvc.myLocale$.subscribe(loc => {
      this.locale = loc;
      this.selectedCountry = loc.country_code;
      this.cdr.detectChanges();
    });

    this.updateStoreArea(this.router.url);
    this.router.events.pipe(filter(e => e instanceof NavigationEnd)).subscribe((e: NavigationEnd) => {
      this.updateStoreArea(e.urlAfterRedirects);
      this.notifOpen = false;
      this.regionOpen = false;
      this.langOpen = false;
      this.aboutOpen = false;
      this.megaMenuOpen = false;
      if (this.user && e.urlAfterRedirects.startsWith('/my-gifts')) {
        this.giftsSvc.refreshPending();
      }
    });
    this.auth.currentUser$.subscribe(u => {
      this.user = u;
      if (u) {
        this.cartSvc.refreshCount();
        this.walletSvc.refresh();
        this.giftsSvc.refreshPending();
        this.social.refreshUnread();
        this.localeSvc.refresh();
        this.startPresenceHeartbeat();
      } else {
        this.cartCount = 0;
        this.walletBalance = 0;
        this.giftPending = 0;
        this.notifUnread = 0;
        this.notifications = [];
        this.giftsSvc.clearPending();
        this.social.clearUnread();
        this.stopPresenceHeartbeat();
        this.localeSvc.refresh();
      }
      this.cdr.detectChanges();
    });
    this.cartSvc.cartCount$.subscribe(n => {
      this.cartCount = n;
      this.cdr.detectChanges();
    });
    this.cartSvc.cartChanged$.subscribe(() => {
      if (this.user) this.cartSvc.refreshCount();
    });
    this.walletSvc.walletBalance$.subscribe(b => {
      this.walletBalance = b ?? 0;
      this.cdr.detectChanges();
    });
    this.giftsSvc.pendingCount$.subscribe(n => {
      this.giftPending = n;
      this.cdr.detectChanges();
    });
    this.social.unreadCount$.subscribe(n => {
      this.notifUnread = n;
      this.cdr.detectChanges();
    });
  }

  get currentCountryName(): string {
    const fromList = this.countries.find(c => c.country_code === this.selectedCountry)?.name;
    return fromList || this.locale?.name || this.locale?.country_name || this.selectedCountry;
  }

  get currentFlag(): string {
    return this.countries.find(c => c.country_code === this.selectedCountry)?.flag
      || this.locale?.flag
      || '🌐';
  }

  private closeMenus(except?: 'dropdown' | 'notif' | 'region' | 'lang' | 'about' | 'mega'): void {
    if (except !== 'dropdown') this.dropdownOpen = false;
    if (except !== 'notif') this.notifOpen = false;
    if (except !== 'region') this.regionOpen = false;
    if (except !== 'lang') this.langOpen = false;
    if (except !== 'about') this.aboutOpen = false;
    if (except !== 'mega') this.megaMenuOpen = false;
  }

  toggleRegion(e: MouseEvent): void {
    e.stopPropagation();
    const next = !this.regionOpen;
    this.closeMenus();
    this.regionOpen = next;
  }

  refreshCartCount(): void {
    this.cartSvc.getCart().subscribe({
      next: (c) => { this.cartCount = c.item_count; },
      error: () => { this.cartCount = 0; },
    });
  }

  toggleNotif(e: MouseEvent): void {
    e.stopPropagation();
    const next = !this.notifOpen;
    this.closeMenus();
    this.notifOpen = next;
    if (this.notifOpen) {
      this.social.getNotifications().subscribe({
        next: res => { this.notifications = res.items || []; },
        error: () => { this.notifications = []; },
      });
    }
  }

  toggleLang(e: MouseEvent): void {
    e.stopPropagation();
    const next = !this.langOpen;
    this.closeMenus();
    this.langOpen = next;
  }

  setLanguage(lang: AppLang): void {
    this.language.setLanguage(lang);
    this.langOpen = false;
  }

  toggleAbout(e: MouseEvent): void {
    e.stopPropagation();
    const next = !this.aboutOpen;
    this.closeMenus();
    this.aboutOpen = next;
  }

  toggleMegaMenu(e: MouseEvent): void {
    e.stopPropagation();
    const next = !this.megaMenuOpen;
    this.closeMenus();
    this.megaMenuOpen = next;
  }

  closeMegaMenu(): void {
    this.megaMenuOpen = false;
  }

  markAllRead(): void {
    this.social.markAllRead().subscribe({
      next: () => {
        this.notifications = this.notifications.map(n => ({ ...n, read: true }));
        this.notifUnread = 0;
      },
    });
  }

  readOne(n: any): void {
    if (!n.read) {
      this.social.markRead(n.notification_id).subscribe({
        next: () => {
          n.read = true;
          this.notifUnread = Math.max(0, this.notifUnread - 1);
        },
      });
    }
  }

  openLogin(): void {
    this.modal.openAuthModal();
  }

  toggleDropdown(): void {
    const next = !this.dropdownOpen;
    this.closeMenus();
    this.dropdownOpen = next;
  }

  closeDropdown(): void {
    this.dropdownOpen = false;
  }

  goToProfile(): void {
    this.closeDropdown();
    this.router.navigate(['/profile']);
  }

  goToLibrary(): void {
    this.closeDropdown();
    this.router.navigate(['/my-library']);
  }

  goFriends(): void {
    this.closeDropdown();
    this.router.navigate(['/my-friends']);
  }

  goSupport(): void {
    this.closeDropdown();
    this.router.navigate(['/my-support']);
  }

  goPartner(): void {
    this.closeDropdown();
    this.router.navigate(['/my-partner']);
  }

  goAdmin(): void {
    this.closeDropdown();
    this.router.navigate(['/admin']);
  }

  goMarketing(): void {
    this.closeDropdown();
    this.router.navigate(['/marketing']);
  }

  get canMarketing(): boolean {
    return this.auth.hasPermission('discount.propose') || this.auth.hasPermission('discount.approve');
  }

  get isAdmin(): boolean {
    return this.user?.role === 'admin';
  }

  get brandHome(): string {
    return this.isAdmin ? '/' : '/store';
  }

  /** Rol con acceso a herramientas de publisher (mega-menú "Para desarrolladores"). */
  get canSeeDevTools(): boolean {
    const r = this.user?.role;
    return r === 'developer' || r === 'publisher' || r === 'partner' || this.isAdmin;
  }

  goFamily(): void {
    this.closeDropdown();
    this.router.navigate(['/my-family']);
  }

  logout(): void {
    this.closeDropdown();
    this.auth.logout();
    this.router.navigate(['/store']);
  }

  @HostListener('document:click', ['$event'])
  onDocClick(e: MouseEvent): void {
    const t = e.target as HTMLElement;
    if (!t.closest('.user-menu')) this.dropdownOpen = false;
    if (!t.closest('.notif-menu')) this.notifOpen = false;
    if (!t.closest('.region-menu')) this.regionOpen = false;
    if (!t.closest('.lang-menu')) this.langOpen = false;
    if (!t.closest('.about-menu')) this.aboutOpen = false;
    if (!t.closest('.mega-menu')) this.megaMenuOpen = false;
  }

  get avatarLabel(): string {
    const name = this.user?.display_name || this.user?.email || '?';
    return name.charAt(0).toUpperCase();
  }

  private updateStoreArea(url: string): void {
    this.isStoreArea = url.startsWith('/store') || url.startsWith('/my-cart')
      || url.startsWith('/my-library') || url.startsWith('/payment')
      || url.startsWith('/my-wallet') || url.startsWith('/my-gifts')
      || url.startsWith('/my-marketplace')
      || url.startsWith('/my-friends') || url.startsWith('/my-support')
      || url.startsWith('/my-partner') || url.startsWith('/my-family')
      || url.startsWith('/profile') || url.startsWith('/account') || url.startsWith('/admin')
      || url.startsWith('/marketing')
      || url.startsWith('/about') || url.startsWith('/how-it-works') || url.startsWith('/contact');
  }

  private startPresenceHeartbeat(): void {
    this.stopPresenceHeartbeat();
    this.social.heartbeat('online').subscribe({ error: () => undefined });
    this.presenceTimer = setInterval(() => {
      this.social.heartbeat('online').subscribe({ error: () => undefined });
    }, 45_000);
  }

  private stopPresenceHeartbeat(): void {
    if (this.presenceTimer) {
      clearInterval(this.presenceTimer);
      this.presenceTimer = null;
    }
  }

  ngOnDestroy(): void {
    this.stopPresenceHeartbeat();
  }
}
