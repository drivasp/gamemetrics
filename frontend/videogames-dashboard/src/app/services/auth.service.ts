import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { BehaviorSubject, Observable, tap } from 'rxjs';

export interface User {
  id: string;
  email: string;
  display_name: string | null;
  avatar: string | null;
  bio: string | null;
  country_code?: string | null;
  role?: 'player' | 'publisher' | 'admin' | 'marketing' | 'finance' | string;
  permissions?: string[];
  auth_provider?: 'email' | 'google' | 'discord' | string;
}

export interface AuthResponse {
  token: string;
  user: User;
}

export interface MessageResponse {
  message: string;
}

export type OAuthProviderId = 'google' | 'discord';

const TOKEN_KEY = 'gamemetrics_token';
const USER_KEY = 'gamemetrics_user';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private base = '/auth';

  private _currentUser$ = new BehaviorSubject<User | null>(this._loadUser());
  readonly currentUser$ = this._currentUser$.asObservable();

  private _loadUser(): User | null {
    try {
      const raw = localStorage.getItem(USER_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  private _save(res: AuthResponse): void {
    localStorage.setItem(TOKEN_KEY, res.token);
    localStorage.setItem(USER_KEY, JSON.stringify(res.user));
    this._currentUser$.next(res.user);
  }

  register(
    email: string,
    password: string,
    displayName: string,
    countryCode: string,
  ): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.base}/register`, {
      email,
      password,
      display_name: displayName,
      country_code: countryCode,
    }).pipe(tap(res => this._save(res)));
  }

  login(email: string, password: string): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.base}/login`, {
      email,
      password,
    }).pipe(tap(res => this._save(res)));
  }

  /** Hidrata la sesión desde un token ya emitido (ej. callback de OAuth). */
  loginWithToken(token: string): Observable<User> {
    return this.http.get<User>(`${this.base}/profile`, {
      headers: new HttpHeaders({ Authorization: `Bearer ${token}` }),
    }).pipe(tap(user => {
      localStorage.setItem(TOKEN_KEY, token);
      localStorage.setItem(USER_KEY, JSON.stringify(user));
      this._currentUser$.next(user);
    }));
  }

  forgotPassword(email: string): Observable<MessageResponse> {
    return this.http.post<MessageResponse>(`${this.base}/password/forgot`, { email });
  }

  resetPassword(token: string, newPassword: string): Observable<MessageResponse> {
    return this.http.post<MessageResponse>(`${this.base}/password/reset`, {
      token,
      new_password: newPassword,
    });
  }

  oauthProviderStatus(): Observable<Record<OAuthProviderId, boolean>> {
    return this.http.get<Record<OAuthProviderId, boolean>>(`${this.base}/oauth/providers`);
  }

  /** Navegación de página completa: el backend redirige al proveedor. */
  oauthLoginUrl(provider: OAuthProviderId): string {
    return `${this.base}/oauth/${provider}/login`;
  }

  logout(): void {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    this._currentUser$.next(null);
  }

  getProfile(): Observable<User> {
    return this.http.get<User>(`${this.base}/profile`, {
      headers: this._authHeaders(),
    }).pipe(tap(user => {
      localStorage.setItem(USER_KEY, JSON.stringify(user));
      this._currentUser$.next(user);
    }));
  }

  updateProfile(data: { display_name?: string; bio?: string }): Observable<User> {
    return this.http.put<User>(`${this.base}/profile`, data, {
      headers: this._authHeaders(),
    }).pipe(tap(user => {
      localStorage.setItem(USER_KEY, JSON.stringify(user));
      this._currentUser$.next(user);
    }));
  }

  uploadAvatar(file: File): Observable<User> {
    const form = new FormData();
    form.append('file', file);
    return this.http.post<User>(`${this.base}/avatar`, form, {
      headers: new HttpHeaders({ Authorization: `Bearer ${this.getToken()}` }),
    }).pipe(tap(user => {
      localStorage.setItem(USER_KEY, JSON.stringify(user));
      this._currentUser$.next(user);
    }));
  }

  isLoggedIn(): boolean {
    return !!this.getToken() && !!this._currentUser$.value;
  }

  getCurrentUser(): User | null {
    return this._currentUser$.value;
  }

  getToken(): string {
    return localStorage.getItem(TOKEN_KEY) ?? '';
  }

  getRole(): string {
    return this._currentUser$.value?.role || 'player';
  }

  isAdmin(): boolean {
    const r = this.getRole();
    return r === 'admin' || r === 'super_admin';
  }

  hasPermission(permission: string): boolean {
    const user = this._currentUser$.value;
    if (user?.permissions?.length) {
      return user.permissions.includes(permission);
    }
    const r = this.getRole();
    if (r === 'super_admin') return true;
    if (permission === 'discount.propose') {
      return ['marketing', 'publisher', 'admin', 'super_admin'].includes(r);
    }
    if (permission === 'discount.approve') {
      return ['finance', 'admin', 'super_admin'].includes(r);
    }
    if (permission === 'discount.config') {
      return ['admin', 'super_admin'].includes(r);
    }
    return false;
  }

  isPublisher(): boolean {
    const r = this.getRole();
    return r === 'publisher' || r === 'admin';
  }

  private _authHeaders(): HttpHeaders {
    return new HttpHeaders({ Authorization: `Bearer ${this.getToken()}` });
  }
}
