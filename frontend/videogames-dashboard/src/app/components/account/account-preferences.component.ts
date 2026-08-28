import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatIconModule } from '@angular/material/icon';
import { LocaleService, UserLocale } from '../../services/locale.service';

@Component({
  selector: 'app-account-preferences',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  templateUrl: './account-preferences.component.html',
  styleUrl: './account-preferences.component.scss',
})
export class AccountPreferencesComponent implements OnInit {
  private localeSvc = inject(LocaleService);
  private cdr = inject(ChangeDetectorRef);

  locale: UserLocale | null = null;

  ngOnInit(): void {
    this.localeSvc.myLocale$.subscribe(loc => {
      this.locale = loc;
      this.cdr.detectChanges();
    });
    this.localeSvc.refresh();
  }
}
