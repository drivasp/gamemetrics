import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatIconModule } from '@angular/material/icon';
import {
  CardFormErrors,
  CardFormState,
  CardSimulationResult,
  detectBrand,
  digitsOnly,
  formatCardNumber,
  formatExpiry,
  isCardFormValid,
  lettersAndSpacesOnly,
  simulateGateway,
  validateCardForm,
} from './card-validators';

@Component({
  selector: 'app-simulated-card-form',
  standalone: true,
  imports: [CommonModule, FormsModule, MatIconModule],
  templateUrl: './simulated-card-form.component.html',
  styleUrl: './simulated-card-form.component.scss',
})
export class SimulatedCardFormComponent implements OnInit {
  @Input() submitLabel = 'Pagar';
  @Input() amountLabel = '';
  @Input() disabled = false;
  @Output() validChange = new EventEmitter<boolean>();
  @Output() pay = new EventEmitter<CardSimulationResult>();

  numberDisplay = '';
  name = '';
  expiry = '';
  cvv = '';
  showCvv = false;
  touched = false;
  errors: CardFormErrors = {};

  ngOnInit(): void {
    this.emitValidity();
  }

  get brand(): string {
    return detectBrand(digitsOnly(this.numberDisplay));
  }

  get brandIcon(): string {
    const b = this.brand;
    if (b === 'visa') return 'credit_card';
    if (b === 'mastercard') return 'credit_card';
    return 'payment';
  }

  get brandLabel(): string {
    const b = this.brand;
    if (b === 'visa') return 'Visa';
    if (b === 'mastercard') return 'Mastercard';
    return 'Tarjeta';
  }

  get formValid(): boolean {
    return isCardFormValid(this.state());
  }

  get payDisabled(): boolean {
    return this.disabled || !this.formValid;
  }

  private state(): CardFormState {
    return {
      numberDigits: digitsOnly(this.numberDisplay),
      name: this.name,
      expiry: this.expiry,
      cvv: this.cvv,
    };
  }

  private emitValidity(): void {
    this.errors = this.touched ? validateCardForm(this.state()) : {};
    this.validChange.emit(this.formValid);
  }

  onNumberKeydown(ev: KeyboardEvent): void {
    if (this.isMeta(ev)) return;
    if (!/^\d$/.test(ev.key)) {
      ev.preventDefault();
    }
  }

  onNumberInput(ev: Event): void {
    const el = ev.target as HTMLInputElement;
    this.numberDisplay = formatCardNumber(el.value);
    el.value = this.numberDisplay;
    this.emitValidity();
  }

  onNameKeydown(ev: KeyboardEvent): void {
    if (this.isMeta(ev)) return;
    if (!/^[a-zA-ZáéíóúÁÉÍÓÚüÜñÑ ]$/.test(ev.key)) {
      ev.preventDefault();
    }
  }

  onNameInput(ev: Event): void {
    const el = ev.target as HTMLInputElement;
    this.name = lettersAndSpacesOnly(el.value).toUpperCase();
    el.value = this.name;
    this.emitValidity();
  }

  onExpiryKeydown(ev: KeyboardEvent): void {
    if (this.isMeta(ev)) return;
    if (!/^\d$/.test(ev.key)) {
      ev.preventDefault();
    }
  }

  onExpiryInput(ev: Event): void {
    const el = ev.target as HTMLInputElement;
    this.expiry = formatExpiry(el.value);
    el.value = this.expiry;
    this.emitValidity();
  }

  onCvvKeydown(ev: KeyboardEvent): void {
    if (this.isMeta(ev)) return;
    if (!/^\d$/.test(ev.key)) {
      ev.preventDefault();
    }
  }

  onCvvInput(ev: Event): void {
    const el = ev.target as HTMLInputElement;
    this.cvv = digitsOnly(el.value).slice(0, 3);
    el.value = this.cvv;
    this.emitValidity();
  }

  toggleCvv(): void {
    this.showCvv = !this.showCvv;
  }

  onSubmit(): void {
    this.touched = true;
    this.errors = validateCardForm(this.state());
    if (!this.formValid) {
      this.validChange.emit(false);
      return;
    }
    this.pay.emit(simulateGateway(digitsOnly(this.numberDisplay)));
  }

  private isMeta(ev: KeyboardEvent): boolean {
    return (
      ev.ctrlKey ||
      ev.metaKey ||
      ev.altKey ||
      [
        'Backspace',
        'Delete',
        'Tab',
        'ArrowLeft',
        'ArrowRight',
        'ArrowUp',
        'ArrowDown',
        'Home',
        'End',
      ].includes(ev.key)
    );
  }
}
