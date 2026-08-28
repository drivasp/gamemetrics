import { Component, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { MatIconModule } from '@angular/material/icon';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-account-security',
  standalone: true,
  imports: [CommonModule, FormsModule, MatIconModule],
  templateUrl: './account-security.component.html',
  styleUrl: './account-security.component.scss',
})
export class AccountSecurityComponent {
  private http = inject(HttpClient);
  private auth = inject(AuthService);
  private cdr = inject(ChangeDetectorRef);

  currentPassword = '';
  newPassword = '';
  confirmPassword = '';
  saving = false;
  msg = '';
  msgErr = false;

  save(): void {
    this.msg = '';
    if (this.newPassword.length < 8) {
      this.msg = 'La nueva contraseña debe tener al menos 8 caracteres';
      this.msgErr = true;
      return;
    }
    if (this.newPassword !== this.confirmPassword) {
      this.msg = 'Las contraseñas no coinciden';
      this.msgErr = true;
      return;
    }

    this.saving = true;
    this.http.post<{ message: string }>(
      '/auth/change-password',
      { current_password: this.currentPassword, new_password: this.newPassword },
      { headers: new HttpHeaders({ Authorization: `Bearer ${this.auth.getToken()}` }) },
    ).subscribe({
      next: res => {
        this.saving = false;
        this.currentPassword = '';
        this.newPassword = '';
        this.confirmPassword = '';
        this.msg = res.message || 'Contraseña actualizada';
        this.msgErr = false;
        this.cdr.detectChanges();
      },
      error: err => {
        this.saving = false;
        this.msg = err?.error?.detail || 'No se pudo cambiar la contraseña';
        this.msgErr = true;
        this.cdr.detectChanges();
      },
    });
  }
}
