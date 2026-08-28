export interface PasswordRule {
  key: string;
  /** Etiqueta en español fija — usada por vistas aún no traducidas (ver labelKey). */
  label: string;
  /** Clave de traducción ngx-translate — usada por vistas ya traducidas (auth-modal). */
  labelKey: string;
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
    { key: 'length', label: 'Al menos 8 caracteres', labelKey: 'AUTH.PASSWORD_STRENGTH.RULE_LENGTH', met: password.length >= 8 },
    { key: 'upper', label: 'Una letra mayúscula', labelKey: 'AUTH.PASSWORD_STRENGTH.RULE_UPPER', met: /[A-Z]/.test(password) },
    { key: 'number', label: 'Un número', labelKey: 'AUTH.PASSWORD_STRENGTH.RULE_NUMBER', met: /[0-9]/.test(password) },
    { key: 'symbol', label: 'Un símbolo (!@#$%...)', labelKey: 'AUTH.PASSWORD_STRENGTH.RULE_SYMBOL', met: /[^A-Za-z0-9]/.test(password) },
  ];
  const score = rules.filter(r => r.met).length;
  const strength: PasswordStrength = !password
    ? 'empty'
    : score <= 1 ? 'weak' : score <= 3 ? 'medium' : 'strong';
  return { score, strength, rules };
}
