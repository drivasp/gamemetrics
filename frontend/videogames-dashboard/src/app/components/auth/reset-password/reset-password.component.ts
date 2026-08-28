import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { AuthService } from '../../../services/auth.service';
import { ModalService } from '../../../services/modal.service';
import { evaluatePasswordStrength, PasswordStrengthResult } from '../../../shared/utils/password-strength';

@Component({
  selector: 'app-reset-password',
  standalone: true,
  imports: [CommonModule, FormsModule, MatIconModule],
  templateUrl: './reset-password.component.html',
  styleUrl: './reset-password.component.scss',
})
export class ResetPasswordComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  private auth = inject(AuthService);
  private modal = inject(ModalService);

  token = '';
  newPassword = '';
  confirmPassword = '';
  showPassword = false;
  loading = false;
  errorMsg = '';
  done = false;
  tokenMissing = false;

  ngOnInit(): void {
    this.token = this.route.snapshot.queryParamMap.get('token') || '';
    this.tokenMissing = !this.token;
  }

  get passwordStrength(): PasswordStrengthResult {
    return evaluatePasswordStrength(this.newPassword);
  }

  submit(): void {
    if (this.tokenMissing) return;
    if (this.passwordStrength.score < 2) {
      this.errorMsg = 'Usa una contraseña más segura (mínimo 8 caracteres)';
      return;
    }
    if (this.newPassword !== this.confirmPassword) {
      this.errorMsg = 'Las contraseñas no coinciden';
      return;
    }
    this.loading = true;
    this.errorMsg = '';
    this.auth.resetPassword(this.token, this.newPassword).subscribe({
      next: () => {
        this.loading = false;
        this.done = true;
      },
      error: (err) => {
        this.loading = false;
        const detail = err?.error?.detail;
        this.errorMsg = typeof detail === 'string' && detail
          ? detail
          : 'No se pudo restablecer la contraseña. El enlace puede haber expirado.';
      },
    });
  }

  goToLogin(): void {
    this.router.navigate(['/']).then(() => this.modal.openAuthModal());
  }
}
