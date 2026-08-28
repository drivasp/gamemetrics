import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { TranslateService, TranslatePipe } from '@ngx-translate/core';
import { AuthService, OAuthProviderId } from '../../../services/auth.service';
import { LocaleService, CountryLocale } from '../../../services/locale.service';
import { MatIconModule } from '@angular/material/icon';
import { ModalService } from '../../../services/modal.service';
import { Router } from '@angular/router';
import { evaluatePasswordStrength, PasswordStrengthResult } from '../../../shared/utils/password-strength';

type AuthView = 'login' | 'register' | 'forgot' | 'forgot-sent';

@Component({
  selector: 'app-auth-modal',
  standalone: true,
  imports: [CommonModule, FormsModule, MatIconModule, TranslatePipe],
  templateUrl: './auth-modal.component.html',
  styleUrl: './auth-modal.component.scss',
})
export class AuthModalComponent implements OnInit {
  private auth = inject(AuthService);
  private locale = inject(LocaleService);
  private modal = inject(ModalService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);
  private translate = inject(TranslateService);

  isOpen = false;
  view: AuthView = 'login';
  loading = false;
  errorMsg = '';
  successMsg = '';

  loginEmail = '';
  loginPassword = '';
  showLoginPassword = false;

  regDisplayName = '';
  regEmail = '';
  regPassword = '';
  regPasswordConfirm = '';
  showRegPassword = false;
  showRegPasswordConfirm = false;
  regCountry = '';
  countries: CountryLocale[] = [];

  forgotEmail = '';

  countryQuery = '';
  countryDropdownOpen = false;

  oauthProviders: Record<OAuthProviderId, boolean> = { google: false, discord: false };
  oauthProvidersLoaded = false;

  ngOnInit(): void {
    this.locale.loadCountries();
    this.locale.countriesList$.subscribe(list => {
      this.countries = list;
      this.cdr.detectChanges();
    });
    this.modal.authModalOpen$.subscribe(open => {
      this.isOpen = open;
      if (open) this._loadOAuthProviders();
      if (!open) this._reset();
      this.cdr.detectChanges();
    });
  }

  private _loadOAuthProviders(): void {
    if (this.oauthProvidersLoaded) return;
    this.auth.oauthProviderStatus().subscribe({
      next: (status) => {
        this.oauthProviders = status;
        this.oauthProvidersLoaded = true;
        this.cdr.detectChanges();
      },
      error: () => {
        this.oauthProviders = { google: false, discord: false };
        this.oauthProvidersLoaded = true;
        this.cdr.detectChanges();
      },
    });
  }

  get passwordStrength(): PasswordStrengthResult {
    return evaluatePasswordStrength(this.regPassword);
  }

  get filteredCountries(): CountryLocale[] {
    const q = this.countryQuery.trim().toLowerCase();
    if (!q) return this.countries;
    return this.countries.filter(c =>
      c.name.toLowerCase().includes(q) || c.country_code.toLowerCase().includes(q)
    );
  }

  get selectedCountry(): CountryLocale | undefined {
    return this.countries.find(c => c.country_code === this.regCountry);
  }

  setView(view: AuthView): void {
    this.view = view;
    this.errorMsg = '';
    this.successMsg = '';
  }

  close(): void {
    this.modal.closeAuthModal();
  }

  onOverlayClick(e: MouseEvent): void {
    if ((e.target as HTMLElement).classList.contains('modal-overlay')) {
      this.close();
    }
  }

  continueWithOAuth(provider: OAuthProviderId): void {
    if (!this.oauthProviders[provider]) return;
    window.location.href = this.auth.oauthLoginUrl(provider);
  }

  toggleCountryDropdown(): void {
    this.countryDropdownOpen = !this.countryDropdownOpen;
    if (this.countryDropdownOpen) this.countryQuery = '';
  }

  selectCountry(c: CountryLocale): void {
    this.regCountry = c.country_code;
    this.countryDropdownOpen = false;
    this.countryQuery = '';
  }

  login(): void {
    if (!this.loginEmail || !this.loginPassword) {
      this.errorMsg = this.translate.instant('AUTH.ERRORS.FILL_ALL_FIELDS');
      return;
    }
    this.loading = true;
    this.errorMsg = '';
    this.cdr.detectChanges();
    this.auth.login(this.loginEmail.trim(), this.loginPassword).subscribe({
      next: () => {
        this.loading = false;
        this.locale.refresh();
        this.close();
        this._goHomeByRole();
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.loading = false;
        this.errorMsg = this._errDetail(err) || this.translate.instant('AUTH.ERRORS.LOGIN_FAILED');
        this.cdr.detectChanges();
      },
    });
  }

  register(): void {
    if (!this.regDisplayName || !this.regEmail || !this.regPassword || !this.regCountry) {
      this.errorMsg = this.translate.instant('AUTH.ERRORS.FILL_ALL_FIELDS_REGISTER');
      return;
    }
    if (this.passwordStrength.score < 2) {
      this.errorMsg = this.translate.instant('AUTH.ERRORS.WEAK_PASSWORD');
      return;
    }
    if (this.regPassword !== this.regPasswordConfirm) {
      this.errorMsg = this.translate.instant('AUTH.ERRORS.PASSWORD_MISMATCH');
      return;
    }
    this.loading = true;
    this.errorMsg = '';
    this.cdr.detectChanges();
    this.auth.register(
      this.regEmail.trim(),
      this.regPassword,
      this.regDisplayName,
      this.regCountry,
    ).subscribe({
      next: () => {
        this.loading = false;
        this.locale.refresh();
        this.close();
        this._goHomeByRole();
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.loading = false;
        this.errorMsg = this._errDetail(err) || this.translate.instant('AUTH.ERRORS.REGISTER_FAILED');
        this.cdr.detectChanges();
      },
    });
  }

  sendForgotPassword(): void {
    if (!this.forgotEmail) {
      this.errorMsg = this.translate.instant('AUTH.ERRORS.EMPTY_EMAIL');
      return;
    }
    this.loading = true;
    this.errorMsg = '';
    this.cdr.detectChanges();
    this.auth.forgotPassword(this.forgotEmail.trim()).subscribe({
      next: (res) => {
        this.loading = false;
        this.successMsg = res.message;
        this.view = 'forgot-sent';
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.loading = false;
        this.errorMsg = this._errDetail(err) || this.translate.instant('AUTH.ERRORS.FORGOT_FAILED');
        this.cdr.detectChanges();
      },
    });
  }

  /** Players/publishers → tienda. Admin → panel ETL. */
  private _goHomeByRole(): void {
    if (this.auth.isAdmin()) {
      this.router.navigate(['/']);
    } else {
      this.router.navigate(['/store']);
    }
  }

  private _errDetail(err: { error?: { detail?: unknown }; status?: number }): string {
    const d = err?.error?.detail;
    if (typeof d === 'string' && d.trim()) return d;
    if (Array.isArray(d)) {
      return d.map((x: { msg?: string }) => x?.msg || JSON.stringify(x)).join(' ');
    }
    if (err?.status === 503) {
      return this.translate.instant('AUTH.ERRORS.SERVICE_UNAVAILABLE');
    }
    if (err?.status === 0) {
      return this.translate.instant('AUTH.ERRORS.NO_CONNECTION');
    }
    return '';
  }

  private _reset(): void {
    this.loginEmail = this.loginPassword = '';
    this.regEmail = this.regPassword = this.regPasswordConfirm = this.regDisplayName = '';
    this.regCountry = '';
    this.forgotEmail = '';
    this.countryQuery = '';
    this.countryDropdownOpen = false;
    this.showLoginPassword = false;
    this.showRegPassword = false;
    this.showRegPasswordConfirm = false;
    this.errorMsg = '';
    this.successMsg = '';
    this.loading = false;
    this.view = 'login';
  }
}
