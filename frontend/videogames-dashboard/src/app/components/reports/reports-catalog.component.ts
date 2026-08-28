import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { timeout, catchError, of } from 'rxjs';
import { ReportsService, ReportCatalogItem } from '../../services/reports.service';

import { CardModule } from 'primeng/card';
import { InputTextModule } from 'primeng/inputtext';
import { IconFieldModule } from 'primeng/iconfield';
import { InputIconModule } from 'primeng/inputicon';
import { SkeletonModule } from 'primeng/skeleton';
import { MessageModule } from 'primeng/message';
import { TagModule } from 'primeng/tag';

@Component({
  selector: 'app-reports-catalog',
  standalone: true,
  imports: [
    CommonModule,
    RouterLink,
    FormsModule,
    CardModule,
    InputTextModule,
    IconFieldModule,
    InputIconModule,
    SkeletonModule,
    MessageModule,
    TagModule,
  ],
  templateUrl: './reports-catalog.component.html',
  styleUrl: './reports-catalog.component.scss',
})
export class ReportsCatalogComponent implements OnInit {
  private reports = inject(ReportsService);
  private cdr = inject(ChangeDetectorRef);

  items: ReportCatalogItem[] = [];
  loading = true;
  error = '';
  generatedAt = '';
  searchTerm = '';

  readonly skeletonPlaceholders = Array.from({ length: 6 });

  ngOnInit(): void {
    this.reports.getCatalog().pipe(
      timeout(15000),
      catchError((err) => {
        this.error = err?.error?.detail || 'No se pudo cargar el catálogo de reportes.';
        this.loading = false;
        this.cdr.detectChanges();
        return of(null);
      }),
    ).subscribe((res) => {
      if (!res) return;
      this.items = res.items || [];
      this.generatedAt = res.generated_at || '';
      this.loading = false;
      this.cdr.detectChanges();
    });
  }

  private matches(item: ReportCatalogItem): boolean {
    const term = this.searchTerm.trim().toLowerCase();
    if (!term) return true;
    return (
      item.code.toLowerCase().includes(term) ||
      item.title.toLowerCase().includes(term) ||
      item.question.toLowerCase().includes(term) ||
      item.area.toLowerCase().includes(term)
    );
  }

  get simples(): ReportCatalogItem[] {
    return this.items.filter((i) => i.type === 'simple' && this.matches(i));
  }

  get compounds(): ReportCatalogItem[] {
    return this.items.filter((i) => i.type === 'compound' && this.matches(i));
  }

  get hasResults(): boolean {
    return this.simples.length > 0 || this.compounds.length > 0;
  }

  get isFiltering(): boolean {
    return this.searchTerm.trim().length > 0;
  }
}
