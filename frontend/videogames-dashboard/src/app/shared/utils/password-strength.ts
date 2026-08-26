export interface PasswordRule {
  key: string;
  label: string;
  met: boolean;
}

export type PasswordStrength = 'empty' | 'weak' | 'medium' | 'strong';

export interface PasswordStrengthResult {
  score: number; // 0-4
  strength: PasswordStrength;
  rules: PasswordRule[];
}

export function evaluatePasswordStrength(password: string): PasswordStrengthResult {
  const rules: PasswordRule[] = [
    { key: 'length', label: 'Al menos 8 caracteres', met: password.length >= 8 },
    { key: 'upper', label: 'Una letra mayúscula', met: /[A-Z]/.test(password) },
    { key: 'number', label: 'Un número', met: /[0-9]/.test(password) },
    { key: 'symbol', label: 'Un símbolo (!@#$%...)', met: /[^A-Za-z0-9]/.test(password) },
  ];
  const score = rules.filter(r => r.met).length;
  const strength: PasswordStrength = !password
    ? 'empty'
    : score <= 1 ? 'weak' : score <= 3 ? 'medium' : 'strong';
  return { score, strength, rules };
}
