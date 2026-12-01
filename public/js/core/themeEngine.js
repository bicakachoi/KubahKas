/**
 * themeEngine.js — Circular Wave Theme Switcher (Limestone <-> Obsidian)
 * Uses Web View Transitions API with R_max = sqrt(max(x, W-x)^2 + max(y, H-y)^2)
 */

const STORAGE_KEY = 'kubahkas_theme';

function getStoredTheme() {
    try {
        const saved = localStorage.getItem(STORAGE_KEY);
        if (saved === 'dark' || saved === 'light') return saved;
    } catch {
        // Ignore storage restrictions
    }
    return 'light';
}

function applyThemeAttribute(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    try {
        localStorage.setItem(STORAGE_KEY, theme);
    } catch {
        // Ignore storage restrictions
    }
    updateThemeButtons(theme);
}

function updateThemeButtons(theme) {
    const buttons = document.querySelectorAll('[data-theme-toggle]');
    const isDark = theme === 'dark';
    for (const btn of buttons) {
        btn.setAttribute('aria-pressed', String(isDark));
        const label = btn.querySelector('[data-theme-label]');
        if (label) {
            label.textContent = isDark ? 'OBSIDIAN' : 'LIMESTONE';
        }
    }
}

function spawnWaveHalo(x, y) {
    const halo = document.createElement('span');
    halo.className = 'theme-wave-halo';
    halo.style.setProperty('--halo-x', `${x}px`);
    halo.style.setProperty('--halo-y', `${y}px`);
    document.body.appendChild(halo);
    halo.addEventListener('animationend', () => halo.remove(), { once: true });
}

export function initThemeEngine() {
    const current = document.documentElement.getAttribute('data-theme') || getStoredTheme();
    applyThemeAttribute(current);

    const buttons = document.querySelectorAll('[data-theme-toggle]');
    for (const btn of buttons) {
        btn.addEventListener('click', (event) => {
            const rect = btn.getBoundingClientRect();
            const x = event.clientX || (rect.left + rect.width / 2);
            const y = event.clientY || (rect.top + rect.height / 2);
            const w = window.innerWidth;
            const h = window.innerHeight;
            const rMax = Math.hypot(Math.max(x, w - x), Math.max(y, h - y));

            const root = document.documentElement;
            root.style.setProperty('--wave-x', `${x}px`);
            root.style.setProperty('--wave-y', `${y}px`);
            root.style.setProperty('--wave-r', `${rMax}px`);

            const nextTheme = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
            const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

            if (!document.startViewTransition || reduceMotion) {
                applyThemeAttribute(nextTheme);
                return;
            }

            spawnWaveHalo(x, y);
            document.startViewTransition(() => {
                applyThemeAttribute(nextTheme);
            });
        });
    }
}
