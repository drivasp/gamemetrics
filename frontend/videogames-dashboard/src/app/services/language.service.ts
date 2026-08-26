import { Injectable, Signal, inject } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';

export type AppLang = 'es' | 'en';

export const SUPPORTED_LANGS: AppLang[] = ['es', 'en'];
const STORAGE_KEY = 'gamemetrics_lang';
const DEFAULT_LANG: AppLang = 'es';

function isSupported(lang: string | null): lang is AppLang {
  return !!lang && (SUPPORTED_LANGS as string[]).includes(lang);
}

/** Lee el idioma guardado sin depender de Angular DI — usado al armar app.config.ts. */
export function getStoredLang(): AppLang {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    return isSupported(saved) ? saved : DEFAULT_LANG;
  } catch {
    return DEFAULT_LANG;
  }
}

@Injectable({ providedIn: 'root' })
export class LanguageService {
  private translate = inject(TranslateService);

  readonly languages = SUPPORTED_LANGS;

  get currentLang(): Signal<string | null> {
    return this.translate.currentLang;
  }

  setLanguage(lang: AppLang): void {
    this.translate.use(lang).subscribe(() => {
      try {
        localStorage.setItem(STORAGE_KEY, lang);
      } catch {
        /* localStorage no disponible (modo privado, etc.) — no bloquea el cambio de idioma */
      }
    });
  }
}
