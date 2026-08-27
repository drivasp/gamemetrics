/**
 * Validaciones de tarjeta simulada (solo cliente).
 * Nunca se envían datos de tarjeta al backend.
 */

export type CardBrand = 'visa' | 'mastercard' | 'unknown';

export const TEST_CARD_APPROVE = '4242424242424242';
export const TEST_CARD_DECLINE = '4000000000000002';

export function digitsOnly(value: string): string {
  return (value || '').replace(/\D/g, '');
}

export function formatCardNumber(raw: string): string {
  const d = digitsOnly(raw).slice(0, 19);
  return d.replace(/(\d{4})(?=\d)/g, '$1 ').trim();
}

export function detectBrand(numberDigits: string): CardBrand {
  const n = digitsOnly(numberDigits);
  if (/^4/.test(n)) return 'visa';
  if (/^(5[1-5])/.test(n)) return 'mastercard';
  if (/^2(2[2-9]|[3-6]\d|7[01]|720)/.test(n.slice(0, 4))) return 'mastercard';
  return 'unknown';
}

/** Longitud aceptada por marca (aproximación práctica). */
export function expectedLength(brand: CardBrand): { min: number; max: number } {
  if (brand === 'visa') return { min: 13, max: 19 };
  if (brand === 'mastercard') return { min: 16, max: 16 };
  return { min: 13, max: 19 };
}

export function luhnValid(numberDigits: string): boolean {
  const n = digitsOnly(numberDigits);
  if (n.length < 13) return false;
  let sum = 0;
  let alt = false;
  for (let i = n.length - 1; i >= 0; i--) {
    let d = parseInt(n[i], 10);
    if (alt) {
      d *= 2;
      if (d > 9) d -= 9;
    }
    sum += d;
    alt = !alt;
  }
  return sum % 10 === 0;
}

export function formatExpiry(raw: string): string {
  const d = digitsOnly(raw).slice(0, 4);
  if (d.length <= 2) return d;
  return `${d.slice(0, 2)}/${d.slice(2)}`;
}

export function parseExpiry(mmYy: string): { month: number; year: number } | null {
  const d = digitsOnly(mmYy);
  if (d.length !== 4) return null;
  const month = parseInt(d.slice(0, 2), 10);
  const yy = parseInt(d.slice(2), 10);
  if (!Number.isFinite(month) || !Number.isFinite(yy)) return null;
  return { month, year: 2000 + yy };
}

export function expiryNotPast(mmYy: string, now = new Date()): boolean {
  const p = parseExpiry(mmYy);
  if (!p || p.month < 1 || p.month > 12) return false;
  const expEnd = new Date(p.year, p.month, 0, 23, 59, 59, 999);
  return expEnd >= now;
}

export function lettersAndSpacesOnly(value: string): string {
  return (value || '').replace(/[^a-zA-ZáéíóúÁÉÍÓÚüÜñÑ\s]/g, '');
}

export interface CardFormErrors {
  number?: string;
  name?: string;
  expiry?: string;
  cvv?: string;
}

export interface CardFormState {
  numberDigits: string;
  name: string;
  expiry: string;
  cvv: string;
}

export function validateCardForm(state: CardFormState): CardFormErrors {
  const errors: CardFormErrors = {};
  const digits = digitsOnly(state.numberDigits);
  const brand = detectBrand(digits);
  const len = expectedLength(brand);

  if (!digits) {
    errors.number = 'Ingresa el número de tarjeta';
  } else if (digits.length < len.min || digits.length > len.max) {
    errors.number = `El número debe tener entre ${len.min} y ${len.max} dígitos`;
  } else if (!luhnValid(digits)) {
    errors.number = 'Número de tarjeta inválido';
  }

  const name = (state.name || '').trim();
  if (!name) {
    errors.name = 'Ingresa el nombre del titular';
  } else if (name.replace(/\s/g, '').length < 2) {
    errors.name = 'Nombre demasiado corto';
  }

  const expDigits = digitsOnly(state.expiry);
  if (expDigits.length !== 4) {
    errors.expiry = 'Usa el formato MM/AA';
  } else {
    const month = parseInt(expDigits.slice(0, 2), 10);
    if (month < 1 || month > 12) {
      errors.expiry = 'Mes inválido (01–12)';
    } else if (!expiryNotPast(state.expiry)) {
      errors.expiry = 'La tarjeta está vencida';
    }
  }

  const cvv = digitsOnly(state.cvv);
  if (cvv.length !== 3) {
    errors.cvv = 'El CVV debe tener 3 dígitos';
  }

  return errors;
}

export function isCardFormValid(state: CardFormState): boolean {
  return Object.keys(validateCardForm(state)).length === 0;
}

export type CardSimulationResult = 'approve' | 'decline' | 'invalid';

export function simulateGateway(numberDigits: string): CardSimulationResult {
  const d = digitsOnly(numberDigits);
  if (!luhnValid(d)) return 'invalid';
  if (d === TEST_CARD_DECLINE) return 'decline';
  if (d === TEST_CARD_APPROVE) return 'approve';
  // Cualquier otra Luhn-válida se aprueba en sandbox simulado
  return 'approve';
}

/** Monto de recarga: solo dígitos + un punto, máx 2 decimales, sin negativos. */
export function sanitizeAmountInput(raw: string): string {
  let s = (raw || '').replace(/[^\d.]/g, '');
  const firstDot = s.indexOf('.');
  if (firstDot !== -1) {
    s =
      s.slice(0, firstDot + 1) +
      s.slice(firstDot + 1).replace(/\./g, '');
  }
  if (firstDot !== -1) {
    const [a, b = ''] = s.split('.');
    s = `${a}.${b.slice(0, 2)}`;
  }
  return s;
}

export function parseAmount(raw: string): number | null {
  const s = sanitizeAmountInput(raw);
  if (!s || s === '.') return null;
  const n = Number(s);
  if (!Number.isFinite(n)) return null;
  return Math.round(n * 100) / 100;
}

export function amountError(raw: string): string | null {
  const s = (raw || '').trim();
  if (!s) return 'Ingresa un monto';
  const n = parseAmount(s);
  if (n == null) return 'Monto inválido';
  if (n <= 0) return 'El monto debe ser mayor que cero';
  if (n < 1) return 'El mínimo de recarga es $1.00';
  return null;
}
