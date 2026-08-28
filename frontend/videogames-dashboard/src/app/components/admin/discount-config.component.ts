import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { ConfigAuditEntry, DiscountConfig, DiscountService } from '../../services/discount.service';

@Component({
  selector: 'app-discount-config',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, MatIconModule, DatePipe],
  templateUrl: './discount-config.component.html',
  styleUrl: './discount-config.component.scss',
})
export class DiscountConfigComponent implements OnInit {
  private discountSvc = inject(DiscountService);
  private cdr = inject(ChangeDetectorRef);

  config: DiscountConfig | null = null;
  audit: ConfigAuditEntry[] = [];
  loading = true;
  saving = false;
  error = '';
  success = '';

  ngOnInit(): void {
    this.reload();
  }

  reload(): void {
    this.loading = true;
    this.discountSvc.getConfig().subscribe({
      next: cfg => {
        this.config = { ...cfg };
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: () => { this.loading = false; this.cdr.markForCheck(); },
    });
    this.discountSvc.getConfigAudit().subscribe({
      next: res => { this.audit = res.items; this.cdr.markForCheck(); },
    });
  }

  save(): void {
    if (!this.config) return;
    this.error = '';
    this.success = '';
    this.saving = true;
    this.discountSvc.updateConfig(this.config).subscribe({
      next: cfg => {
        this.config = cfg;
        this.saving = false;
        this.success = 'Configuración guardada correctamente';
        this.cdr.markForCheck();
        this.discountSvc.getConfigAudit().subscribe(res => { this.audit = res.items; this.cdr.markForCheck(); });
      },
      error: err => {
        this.saving = false;
        this.error = err.error?.detail || 'Error al guardar';
        this.cdr.markForCheck();
      },
    });
  }
}
