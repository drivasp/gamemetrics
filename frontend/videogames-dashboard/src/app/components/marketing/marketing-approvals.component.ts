import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule, CurrencyPipe, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';
import { DiscountProposal, DiscountService } from '../../services/discount.service';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-marketing-approvals',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, MatIconModule, CurrencyPipe, DatePipe],
  templateUrl: './marketing-approvals.component.html',
  styleUrl: './marketing-approvals.component.scss',
})
export class MarketingApprovalsComponent implements OnInit {
  private discountSvc = inject(DiscountService);
  private cdr = inject(ChangeDetectorRef);
  auth = inject(AuthService);

  items: DiscountProposal[] = [];
  loading = true;
  error = '';
  rejectCode = '';
  rejectReason = '';

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.loading = true;
    this.discountSvc.getPending().subscribe({
      next: res => {
        this.items = res.items;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: err => {
        this.error = err.error?.detail || 'No se pudo cargar la bandeja';
        this.loading = false;
        this.cdr.markForCheck();
      },
    });
  }

  canApprove(item: DiscountProposal): boolean {
    const me = this.auth.getCurrentUser()?.id;
    return !!me && item.created_by !== me;
  }

  approve(code: string): void {
    this.discountSvc.approve(code).subscribe({
      next: () => this.load(),
      error: err => { this.error = err.error?.detail || 'Error al aprobar'; this.cdr.markForCheck(); },
    });
  }

  openReject(code: string): void {
    this.rejectCode = code;
    this.rejectReason = '';
  }

  confirmReject(): void {
    if (!this.rejectCode || this.rejectReason.trim().length < 3) return;
    this.discountSvc.reject(this.rejectCode, this.rejectReason.trim()).subscribe({
      next: () => {
        this.rejectCode = '';
        this.load();
      },
      error: err => { this.error = err.error?.detail || 'Error al rechazar'; this.cdr.markForCheck(); },
    });
  }
}
