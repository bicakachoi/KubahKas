/**
 * i18nEngine.js — 5-Language Instant DOM Re-Hydration Engine (ID, EN, ZH, JA, DE)
 */

import id from '../i18n/id.js';
import en from '../i18n/en.js';
import zh from '../i18n/zh.js';
import ja from '../i18n/ja.js';
import de from '../i18n/de.js';

const STORAGE_KEY = 'kubahkas_lang';
const DICTS = { id, en, zh, ja, de };
const SUPPORTED = Object.keys(DICTS);

function getInitialLang() {
    try {
        const saved = localStorage.getItem(STORAGE_KEY);
        if (saved && SUPPORTED.includes(saved)) return saved;
    } catch {
        // Ignore storage errors
    }
    return 'id';
}

export function applyLanguage(lang) {
    const safeLang = SUPPORTED.includes(lang) ? lang : 'id';
    const dict = DICTS[safeLang];

    document.documentElement.lang = safeLang;
    try {
        localStorage.setItem(STORAGE_KEY, safeLang);
    } catch {
        // Ignore storage errors
    }

    const textNodes = document.querySelectorAll('[data-i18n]');
    for (const el of textNodes) {
        const key = el.getAttribute('data-i18n');
        if (key && dict[key]) {
            el.textContent = dict[key];
        }
    }

    const placeholders = document.querySelectorAll('[data-i18n-placeholder]');
    for (const el of placeholders) {
        const key = el.getAttribute('data-i18n-placeholder');
        if (key && dict[key]) {
            el.setAttribute('placeholder', dict[key]);
        }
    }

    const buttons = document.querySelectorAll('[data-lang-btn]');
    for (const btn of buttons) {
        const active = btn.getAttribute('data-lang-btn') === safeLang;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', String(active));
    }
}

export function initI18nEngine() {
    const initial = getInitialLang();
    applyLanguage(initial);

    const buttons = document.querySelectorAll('[data-lang-btn]');
    for (const btn of buttons) {
        btn.addEventListener('click', () => {
            const lang = btn.getAttribute('data-lang-btn');
            if (lang) applyLanguage(lang);
        });
    }
}
