import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatIconModule } from '@angular/material/icon';
import { TranslateService, TranslatePipe } from '@ngx-translate/core';
import { ContactService } from '../../services/contact.service';

const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

@Component({
  selector: 'app-contact',
  standalone: true,
  imports: [CommonModule, FormsModule, MatIconModule, TranslatePipe],
  templateUrl: './contact.component.html',
  styleUrl: './about-pages.scss',
})
export class ContactComponent {
  private contact = inject(ContactService);
  private translate = inject(TranslateService);

  name = '';
  email = '';
  message = '';

  sending = false;
  sent = false;
  errorMsg = '';

  submit(): void {
    if (!this.name.trim() || !this.email.trim() || !this.message.trim()) {
      this.errorMsg = this.translate.instant('CONTACT_PAGE.ERROR_REQUIRED');
      return;
    }
    if (!EMAIL_RE.test(this.email.trim())) {
      this.errorMsg = this.translate.instant('CONTACT_PAGE.ERROR_EMAIL');
      return;
    }
    this.sending = true;
    this.errorMsg = '';
    this.contact.sendMessage({
      name: this.name.trim(),
      email: this.email.trim(),
      message: this.message.trim(),
    }).subscribe({
      next: () => {
        this.sending = false;
        this.sent = true;
      },
      error: () => {
        this.sending = false;
        this.errorMsg = this.translate.instant('CONTACT_PAGE.ERROR_SUBMIT');
      },
    });
  }

  sendAnother(): void {
    this.sent = false;
    this.name = '';
    this.email = '';
    this.message = '';
  }
}
