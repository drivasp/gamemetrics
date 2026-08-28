import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatIconModule } from '@angular/material/icon';
import { AuthService, User } from '../../services/auth.service';
import { LocaleService, UserLocale } from '../../services/locale.service';

@Component({
  selector: 'app-account-settings',
  standalone: true,
  imports: [CommonModule, FormsModule, MatIconModule],
  templateUrl: './account-settings.component.html',
  styleUrl: './account-settings.component.scss',
})
export class AccountSettingsComponent implements OnInit {
  private auth = inject(AuthService);
  private localeSvc = inject(LocaleService);
  private cdr = inject(ChangeDetectorRef);

  user: User | null = null;
  locale: UserLocale | null = null;
  editDisplayName = '';
  editBio = '';
  saving = false;
  msg = '';
  msgErr = false;

  ngOnInit(): void {
    this.user = this.auth.getCurrentUser();
    this.auth.getProfile().subscribe({
      next: u => {
        this.user = u;
        this.editDisplayName = u.display_name ?? '';
        this.editBio = u.bio ?? '';
        this.cdr.detectChanges();
      },
      error: () => {},
    });
    this.localeSvc.myLocale$.subscribe(loc => {
      this.locale = loc;
      this.cdr.detectChanges();
    });
    this.localeSvc.refresh();
  }

  save(): void {
    this.saving = true;
    this.msg = '';
    this.auth.updateProfile({
      display_name: this.editDisplayName.trim() || undefined,
      bio: this.editBio.trim() || undefined,
    }).subscribe({
      next: u => {
        this.user = u;
        this.saving = false;
        this.msg = 'Cambios guardados correctamente';
        this.msgErr = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.saving = false;
        this.msg = 'No se pudieron guardar los cambios';
        this.msgErr = true;
        this.cdr.detectChanges();
      },
    });
  }

  onAvatarChange(e: Event): void {
    const file = (e.target as HTMLInputElement).files?.[0];
    if (!file) return;
    this.auth.uploadAvatar(file).subscribe({
      next: u => {
        this.user = u;
        this.cdr.detectChanges();
      },
      error: () => {},
    });
  }

  get avatarLabel(): string {
    const name = this.user?.display_name || this.user?.email || '?';
    return name.charAt(0).toUpperCase();
  }
}
