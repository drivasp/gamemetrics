import { Component, OnInit, inject, ChangeDetectorRef, effect } from '@angular/core';
import { CommonModule, CurrencyPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { timeout, catchError, of } from 'rxjs';
import { ReportsService, ReportPayload } from '../../services/reports.service';
import { ThemeService } from '../../services/theme.service';

import { TableModule, Table } from 'primeng/table';
import { CardModule } from 'primeng/card';
import { TagModule } from 'primeng/tag';
import { SkeletonModule } from 'primeng/skeleton';
import { MessageModule } from 'primeng/message';
import { SelectModule } from 'primeng/select';
import { ButtonModule } from 'primeng/button';
import { ChartModule } from 'primeng/chart';
import { InputTextModule } from 'primeng/inputtext';
import { IconFieldModule } from 'primeng/iconfield';
import { InputIconModule } from 'primeng/inputicon';

interface ChartConfig {
  type: 'bar' | 'line';
  data: any;
  options: any;
}

const CHART_COLORS = {
  dark: { text: '#aaa', grid: '#2a2a3e', surface: '#1a1a2e', data: '#06b6d4', tooltipBg: '#22223a' },
  light: { text: '#555', grid: '#dde1ea', surface: '#ffffff', data: '#06b6d4', tooltipBg: '#ffffff' },
};

function hexToRgba(hex: string, alpha: number): string {
  const n = parseInt(hex.replace('#', ''), 16);
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

@Component({
  selector: 'app-report-viewer',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    RouterLink,
    CurrencyPipe,
    TableModule,
    CardModule,
    TagModule,
    SkeletonModule,
    MessageModule,
    SelectModule,
    ButtonModule,
    ChartModule,
    InputTextModule,
    IconFieldModule,
    InputIconModule,
  ],
  templateUrl: './report-viewer.component.html',
  styleUrl: './report-viewer.component.scss',
})
export class ReportViewerComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private reports = inject(ReportsService);
  private cdr = inject(ChangeDetectorRef);
  readonly themeSvc = inject(ThemeService);

  code = '';
  payload: ReportPayload | null = null;
  loading = true;
  error = '';
  statusFilter = '';
  partnerId = '';
  week = 1;
  dateFrom = '';
  dateTo = '';
  csvBusy = false;
  chart: ChartConfig | null = null;

  readonly partnerFilterCodes = new Set(['GM-C02', 'GM-S12', 'GM-S13']);
  readonly weekFilterCodes = new Set(['GM-C04', 'GM-C05', 'GM-C06', 'GM-C07']);
  readonly dateRangeFilterCodes = new Set(['GM-C08']);
  readonly chartableCodes = new Set(['GM-C05', 'GM-C06', 'GM-C08', 'GM-C09']);
  readonly weeks = Array.from({ length: 17 }, (_, i) => i + 1);
  readonly statusOptionsS01 = ['pending', 'approved', 'rejected'];
  readonly statusOptionsS03 = ['open', 'closed'];

  constructor() {
    // Los canvases de Chart.js no leen variables CSS: cuando cambia el tema
    // hay que reconstruir data/options con los colores literales del tema
    // nuevo. El efecto reacciona a themeSvc.theme(); usa el payload actual.
    effect(() => {
      this.themeSvc.theme();
      this.chart = this.buildChart();
      this.cdr.markForCheck();
    });
  }

  ngOnInit(): void {
    this.route.paramMap.subscribe((pm) => {
      this.code = (pm.get('code') || '').toUpperCase();
      this.statusFilter = this.code === 'GM-S03' ? 'open' : this.code === 'GM-S01' ? 'pending' : '';
      this.partnerId = '';
      this.week = 1;
      this.dateFrom = '';
      this.dateTo = '';
      this.reload();
    });
  }

  private buildOpts(): { status?: string; partner_id?: string; week?: number; date_from?: string; date_to?: string } {
    const opts: { status?: string; partner_id?: string; week?: number; date_from?: string; date_to?: string } = {};
    if (this.code === 'GM-S01') opts.status = this.statusFilter || 'pending';
    if (this.code === 'GM-S03') opts.status = this.statusFilter || 'open';
    if (this.partnerFilterCodes.has(this.code) && this.partnerId) {
      opts.partner_id = this.partnerId;
    }
    if (this.weekFilterCodes.has(this.code)) opts.week = this.week || 1;
    if (this.dateRangeFilterCodes.has(this.code)) {
      if (this.dateFrom) opts.date_from = this.dateFrom;
      if (this.dateTo) opts.date_to = this.dateTo;
    }
    return opts;
  }

  reload(): void {
    if (!this.code) return;
    this.loading = true;
    this.error = '';
    this.payload = null;
    this.chart = null;
    this.cdr.detectChanges();

    this.reports.getReport(this.code, this.buildOpts()).pipe(
      timeout(45000),
      catchError((err) => {
        this.error = err?.error?.detail || 'No se pudo generar el informe.';
        this.loading = false;
        this.cdr.detectChanges();
        return of(null);
      }),
    ).subscribe((res) => {
      if (!res) return;
      this.payload = res;
      if (res.filters?.['status']) this.statusFilter = String(res.filters['status']);
      if (res.filters?.['partner_id'] !== undefined) {
        this.partnerId = String(res.filters['partner_id'] || '');
      }
      if (res.filters?.['week'] !== undefined) {
        this.week = Number(res.filters['week']) || 1;
      }
      if (res.filters?.['date_from'] !== undefined) {
        this.dateFrom = String(res.filters['date_from'] || '');
      }
      if (res.filters?.['date_to'] !== undefined) {
        this.dateTo = String(res.filters['date_to'] || '');
      }
      this.chart = this.buildChart();
      this.loading = false;
      this.cdr.detectChanges();
    });
  }

  exportPdf(): void {
    window.print();
  }

  exportCsv(): void {
    if (!this.code || this.csvBusy) return;
    this.csvBusy = true;

    this.reports.downloadCsv(this.code, this.buildOpts()).subscribe({
      next: (blob) => {
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${this.code}.csv`;
        a.click();
        URL.revokeObjectURL(url);
        this.csvBusy = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.csvBusy = false;
        this.error = 'No se pudo exportar el CSV.';
        this.cdr.detectChanges();
      },
    });
  }

  cellValue(row: Record<string, unknown>, key: string): string | number {
    const v = row[key];
    if (typeof v === 'number' || typeof v === 'string') return v;
    if (v == null) return '';
    return String(v);
  }

  cellKind(key: string, row: Record<string, unknown>): 'money' | 'pill' | 'text' {
    if (this.isMoneyKey(key) || (key === 'value' && row['unit'] === 'USD')) return 'money';
    if (key === 'status' || key === 'submission_status' || key === 'priority') return 'pill';
    return 'text';
  }

  isMoneyKey(key: string): boolean {
    return /amount|revenue|fee|net|gross|gmv|paid_out/i.test(key);
  }

  formatKpi(value: string | number, format: string): string {
    if (format === 'text') return String(value ?? '—');
    if (format === 'currency') {
      const n = Number(value);
      return Number.isFinite(n)
        ? n.toLocaleString('en-US', { style: 'currency', currency: 'USD' })
        : '—';
    }
    const n = Number(value);
    return Number.isFinite(n) ? n.toLocaleString('en-US') : String(value ?? '—');
  }

  tagSeverity(value: unknown): 'success' | 'warn' | 'danger' | 'info' | 'secondary' {
    const v = String(value ?? '').toLowerCase();
    if (['pending', 'open', 'high'].includes(v)) return 'warn';
    if (['approved', 'paid', 'active'].includes(v)) return 'success';
    if (['rejected', 'closed'].includes(v)) return 'danger';
    return 'secondary';
  }

  asString(value: unknown): string {
    return String(value ?? '');
  }

  get columnKeys(): string[] {
    return this.payload?.meta.columns.map((c) => c.key) ?? [];
  }

  onGlobalFilter(table: Table, event: Event): void {
    const value = (event.target as HTMLInputElement).value;
    table.filterGlobal(value, 'contains');
  }

  // ── Gráficas (solo para los informes compuestos donde un chart aporta algo
  //    real: comparar magnitud entre categorías o ver una tendencia en el
  //    tiempo. Los informes de puros KPI/valor único (GM-C01..04) se quedan
  //    con las tarjetas KPI: forzar un gráfico de una sola barra no aporta,
  //    según la guía de dataviz del proyecto. ──────────────────────────────

  private buildChart(): ChartConfig | null {
    if (!this.payload || !this.chartableCodes.has(this.code)) return null;
    const rows = this.payload.rows;
    if (!rows.length) return null;
    const colors = this.themeSvc.theme() === 'light' ? CHART_COLORS.light : CHART_COLORS.dark;

    switch (this.code) {
      case 'GM-C05':
        return this.categoryBar(rows, 'genre', 'game_count', colors);
      case 'GM-C06':
        return this.categoryBar(rows, 'platform', 'game_count', colors);
      case 'GM-C09':
        return this.categoryBar(rows, 'company_name', 'gross_revenue', colors, 'y');
      case 'GM-C08':
        return this.trendLine(rows, 'fecha', 'gmv', colors);
      default:
        return null;
    }
  }

  private baseOptions(colors: typeof CHART_COLORS.dark, indexAxis: 'x' | 'y'): any {
    return {
      indexAxis,
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: colors.tooltipBg,
          titleColor: colors.text,
          bodyColor: colors.text,
          borderColor: colors.grid,
          borderWidth: 1,
          padding: 8,
        },
      },
      scales: {
        x: {
          grid: { color: colors.grid, drawTicks: false },
          ticks: { color: colors.text },
          border: { display: false },
          // min:0 en vez de solo beginAtZero -- con datasets suavizados
          // (tension) Chart.js puede agregar un tick "prolijo" bajo cero
          // aunque no haya valores negativos; min lo fija de verdad.
          ...(indexAxis === 'y' ? { min: 0 } : {}),
        },
        y: {
          grid: { color: colors.grid, drawTicks: false },
          ticks: { color: colors.text },
          border: { display: false },
          ...(indexAxis === 'x' ? { min: 0 } : {}),
        },
      },
    };
  }

  private categoryBar(
    rows: Record<string, unknown>[],
    labelKey: string,
    valueKey: string,
    colors: typeof CHART_COLORS.dark,
    indexAxis: 'x' | 'y' = 'x',
  ): ChartConfig {
    // Top 12 para que el eje de categorías no se sature; el resto sigue
    // disponible completo en la tabla de abajo.
    const top = [...rows]
      .sort((a, b) => Number(b[valueKey] ?? 0) - Number(a[valueKey] ?? 0))
      .slice(0, 12);
    const labels = top.map((r) => String(r[labelKey] ?? '—'));
    const data = top.map((r) => Number(r[valueKey]) || 0);
    const radius = indexAxis === 'y'
      ? { topLeft: 0, bottomLeft: 0, topRight: 4, bottomRight: 4 }
      : { topLeft: 4, topRight: 4, bottomLeft: 0, bottomRight: 0 };

    return {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          data,
          backgroundColor: colors.data,
          borderRadius: radius,
          maxBarThickness: 24,
          categoryPercentage: 0.7,
        }],
      },
      options: this.baseOptions(colors, indexAxis),
    };
  }

  private trendLine(
    rows: Record<string, unknown>[],
    labelKey: string,
    valueKey: string,
    colors: typeof CHART_COLORS.dark,
  ): ChartConfig {
    const sorted = [...rows].sort((a, b) => String(a[labelKey]).localeCompare(String(b[labelKey])));
    const labels = sorted.map((r) => String(r[labelKey] ?? '—'));
    const data = sorted.map((r) => Number(r[valueKey]) || 0);

    return {
      type: 'line',
      data: {
        labels,
        datasets: [{
          data,
          borderColor: colors.data,
          backgroundColor: hexToRgba(colors.data, 0.1),
          fill: true,
          tension: 0.25,
          borderWidth: 2,
          pointRadius: 3,
          pointBackgroundColor: colors.data,
          pointBorderColor: colors.surface,
          pointBorderWidth: 2,
        }],
      },
      options: this.baseOptions(colors, 'x'),
    };
  }
}
