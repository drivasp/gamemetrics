import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { AuthService } from './auth.service';

export interface DiscountConfig {
  min_discount_pct: number;
  max_discount_pct: number;
  max_launch_discount_pct: number;
  cooldown_days: number;
  min_duration_days: number;
  max_duration_days: number;
  price_floor: number;
  block_price_change_when_active: boolean;
  require_approval_all: boolean;
  auto_approve_below_pct: number;
  updated_by?: string;
  updated_at?: number;
}

export interface DiscountProposal {
  coupon_code: string;
  discount_type: string;
  discount_value: number;
  max_uses: number;
  valid_from: number;
  valid_until: number;
  status: string;
  created_by: string;
  created_at: number;
  approved_by?: string;
  approved_at?: number;
  rejection_reason?: string;
  is_launch_discount: boolean;
  product_scope: string;
  impact?: {
    products: Array<{
      product_id: string;
      base_price: number;
      final_price: number;
      margin_impact: number;
    }>;
  };
}

export interface CouponSummary {
  coupon_code: string;
  discount_type: string;
  discount_value: number;
  max_uses: number;
  uses_count: number;
  valid_from: number;
  valid_until: number;
  status: string;
  effective_status: string;
  created_by: string;
  created_at: number;
  approved_by?: string;
  is_launch_discount: boolean;
  product_scope: string;
  scope_type: string;
  scope_value: string;
  audience_type: string;
  savings: number;
  redemptions: number;
  assignments?: number;
}

export interface ConfigAuditEntry {
  audit_id: string;
  parameter_name: string;
  old_value: string;
  new_value: string;
  changed_by: string;
  changed_at: number;
}

@Injectable({ providedIn: 'root' })
export class DiscountService {
  private http = inject(HttpClient);
  private auth = inject(AuthService);
  private base = '/discounts';

  private headers(): HttpHeaders {
    return new HttpHeaders({ Authorization: `Bearer ${this.auth.getToken()}` });
  }

  getConfig(): Observable<DiscountConfig> {
    return this.http.get<DiscountConfig>(`${this.base}/config`, { headers: this.headers() });
  }

  updateConfig(body: Partial<DiscountConfig>): Observable<DiscountConfig> {
    return this.http.put<DiscountConfig>(`${this.base}/config`, body, { headers: this.headers() });
  }

  getConfigAudit(): Observable<{ items: ConfigAuditEntry[] }> {
    return this.http.get<{ items: ConfigAuditEntry[] }>(`${this.base}/config/audit`, { headers: this.headers() });
  }

  propose(body: {
    coupon_code: string;
    discount_type: string;
    discount_value: number;
    max_uses: number;
    valid_from: number;
    valid_until: number;
    product_scope: string;
    is_launch_discount: boolean;
    scope_type?: string;
    scope_value?: string;
    audience_type?: string;
  }): Observable<{ ok: boolean; discount: DiscountProposal }> {
    return this.http.post<{ ok: boolean; discount: DiscountProposal }>(
      `${this.base}/propose`, body, { headers: this.headers() },
    );
  }

  scopePreview(scope_type: string, scope_value: string): Observable<{ scope_type: string; count: number }> {
    return this.http.post<{ scope_type: string; count: number }>(
      `${this.base}/scope/preview`, { scope_type, scope_value }, { headers: this.headers() },
    );
  }

  assign(code: string, user_ref: string): Observable<{ ok: boolean; assignment: any }> {
    return this.http.post<{ ok: boolean; assignment: any }>(
      `${this.base}/${encodeURIComponent(code)}/assign`, { user_ref }, { headers: this.headers() },
    );
  }

  getMine(): Observable<{ items: DiscountProposal[] }> {
    return this.http.get<{ items: DiscountProposal[] }>(`${this.base}/mine`, { headers: this.headers() });
  }

  getAll(status?: string): Observable<{ items: CouponSummary[] }> {
    const qs = status ? `?status=${encodeURIComponent(status)}` : '';
    return this.http.get<{ items: CouponSummary[] }>(`${this.base}/all${qs}`, { headers: this.headers() });
  }

  getPending(): Observable<{ items: DiscountProposal[] }> {
    return this.http.get<{ items: DiscountProposal[] }>(`${this.base}/pending`, { headers: this.headers() });
  }

  approve(code: string): Observable<{ ok: boolean; discount: DiscountProposal }> {
    return this.http.post<{ ok: boolean; discount: DiscountProposal }>(
      `${this.base}/${encodeURIComponent(code)}/approve`, {}, { headers: this.headers() },
    );
  }

  reject(code: string, reason: string): Observable<{ ok: boolean; discount: DiscountProposal }> {
    return this.http.post<{ ok: boolean; discount: DiscountProposal }>(
      `${this.base}/${encodeURIComponent(code)}/reject`, { reason }, { headers: this.headers() },
    );
  }

  deactivate(code: string): Observable<{ ok: boolean; discount: DiscountProposal }> {
    return this.http.post<{ ok: boolean; discount: DiscountProposal }>(
      `${this.base}/${encodeURIComponent(code)}/deactivate`, {}, { headers: this.headers() },
    );
  }

  remove(code: string): Observable<{ ok: boolean; discount: DiscountProposal }> {
    return this.http.delete<{ ok: boolean; discount: DiscountProposal }>(
      `${this.base}/${encodeURIComponent(code)}`, { headers: this.headers() },
    );
  }
}
