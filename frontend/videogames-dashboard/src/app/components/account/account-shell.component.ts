import { Component, OnInit, OnDestroy, inject, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink, RouterLinkActive, RouterOutlet, NavigationEnd } from '@angular/router';
import { filter, Subscription } from 'rxjs';
import { MatIconModule } from '@angular/material/icon';
import { AuthService } from '../../services/auth.service';

interface NavItem {
  label: string;
  route: string;
  icon: string;
  exact?: boolean;
  soon?: boolean;
}

interface NavSection {
  title: string;
  items: NavItem[];
}

@Component({
  selector: 'app-account-shell',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive, RouterOutlet, MatIconModule],
  templateUrl: './account-shell.component.html',
  styleUrl: './account-shell.component.scss',
})
export class AccountShellComponent implements OnInit, OnDestroy {
  private auth = inject(AuthService);
  private router = inject(Router);
  private navSub: Subscription | null = null;

  sidebarOpen = false;
  isMobile = false;

  readonly sections: NavSection[] = [
    {
      title: 'Ajustes',
      items: [
        { label: 'Configuración de la cuenta', route: '/account', icon: 'person', exact: true },
        { label: 'Contraseña y seguridad', route: '/account/security', icon: 'lock' },
        { label: 'Preferencias', route: '/account/preferences', icon: 'tune' },
      ],
    },
    {
      title: 'Pagos y recompensas',
      items: [
        { label: 'Configuración de pagos', route: '/account/payments', icon: 'credit_card' },
        { label: 'Transacciones', route: '/account/transactions', icon: 'receipt_long' },
        { label: 'Saldo / Recargar', route: '/account/wallet', icon: 'account_balance_wallet' },
        { label: 'Canjear código', route: '/account/redeem', icon: 'redeem', soon: true },
        { label: 'Logros y recompensas', route: '/account/rewards', icon: 'emoji_events', soon: true },
      ],
    },
  ];

  ngOnInit(): void {
    this.checkMobile();
    this.navSub = this.router.events
      .pipe(filter(e => e instanceof NavigationEnd))
      .subscribe(() => this.closeSidebar());
  }

  ngOnDestroy(): void {
    this.navSub?.unsubscribe();
  }

  @HostListener('window:resize')
  onResize(): void {
    this.checkMobile();
    if (!this.isMobile) this.sidebarOpen = false;
  }

  toggleSidebar(): void {
    this.sidebarOpen = !this.sidebarOpen;
  }

  closeSidebar(): void {
    this.sidebarOpen = false;
  }

  private checkMobile(): void {
    this.isMobile = typeof window !== 'undefined' && window.innerWidth <= 900;
  }

  get user() {
    return this.auth.getCurrentUser();
  }

  get avatarLabel(): string {
    const name = this.user?.display_name || this.user?.email || '?';
    return name.charAt(0).toUpperCase();
  }
}
