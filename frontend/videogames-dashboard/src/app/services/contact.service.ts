import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface ContactMessage {
  name: string;
  email: string;
  message: string;
}

export interface ContactResponse {
  message: string;
}

@Injectable({ providedIn: 'root' })
export class ContactService {
  private http = inject(HttpClient);
  private base = '/contact';

  sendMessage(payload: ContactMessage): Observable<ContactResponse> {
    return this.http.post<ContactResponse>(`${this.base}/message`, payload);
  }
}
