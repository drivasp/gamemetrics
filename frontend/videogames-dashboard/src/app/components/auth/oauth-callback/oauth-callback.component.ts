import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { AuthService } from '../../../services/auth.service';
import { LocaleService } from '../../../services/locale.service';

const ERROR_MESSAGES: Record<string, string> = {
  access_denied: 'Cancelaste el inicio de sesión con el proveedor.',
  invalid_state: 'La solicitud expiró o no es válida. Intenta de nuevo.',
  provider_not_configured: 'Este proveedor no está configurado todavía.',
  unknown_provider: 'Proveedor no soportado.',
  oauth_failed: 'No se pudo completar la autenticación con el proveedor.',
  email_missing: 'El proveedor no compartió un email para tu cuenta.',
  email_not_verified: 'Tu email no está verificado en el proveedor.',
  account_error: 'No se pudo crear o vincular tu cuenta. Intenta de nuevo.',
};

@Component({
  selector: 'app-oauth-callback',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  templateUrl: './oauth-callback.component.html',
  styleUrl: './oauth-callback.component.scss',
})
export class OAuthCallbackComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  private auth = inject(AuthService);
  private locale = inject(LocaleService);

  status: 'loading' | 'error' = 'loading';
  errorMsg = '';

  ngOnInit(): void {
    const params = this.route.snapshot.queryParamMap;
    const error = params.get('error');
    const token = params.get('token');

    if (error) {
      this.status = 'error';
      this.errorMsg = ERROR_MESSAGES[error] || 'No se pudo iniciar sesión.';
      return;
    }
    if (!token) {
      this.status = 'error';
      this.errorMsg = 'No se recibió una sesión válida.';
      return;
    }

    this.auth.loginWithToken(token).subscribe({
      next: () => {
        this.locale.refresh();
        this._goHome();
      },
      error: () => {
        this.status = 'error';
        this.errorMsg = 'No se pudo completar el inicio de sesión.';
      },
    });
  }

  goHome(): void {
    this._goHome();
  }

  private _goHome(): void {
    this.router.navigate([this.auth.isAdmin() ? '/' : '/store']);
  }
}
