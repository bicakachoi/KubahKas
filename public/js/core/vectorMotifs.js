/**
 * vectorMotifs.js — Mathematical Blueprint & Guilloché Vector Motif Injector
 * Generates lightweight inline SVG patterns: guilloche, golden-ratio, lattice, seal
 */

const MOTIFS = {
    guilloche: `
        <svg viewBox="0 0 160 160" fill="none" aria-hidden="true">
            <circle cx="80" cy="80" r="68" stroke="currentColor" stroke-width="0.9" stroke-dasharray="3 3"/>
            <circle cx="80" cy="80" r="54" stroke="currentColor" stroke-width="0.8"/>
            <circle cx="80" cy="80" r="40" stroke="currentColor" stroke-width="0.8" stroke-dasharray="6 2"/>
            <ellipse cx="80" cy="80" rx="68" ry="28" stroke="currentColor" stroke-width="0.7" transform="rotate(30 80 80)"/>
            <ellipse cx="80" cy="80" rx="68" ry="28" stroke="currentColor" stroke-width="0.7" transform="rotate(90 80 80)"/>
            <ellipse cx="80" cy="80" rx="68" ry="28" stroke="currentColor" stroke-width="0.7" transform="rotate(150 80 80)"/>
        </svg>`,
    'golden-ratio': `
        <svg viewBox="0 0 160 160" fill="none" aria-hidden="true">
            <rect x="12" y="12" width="136" height="136" stroke="currentColor" stroke-width="0.8"/>
            <line x1="96" y1="12" x2="96" y2="148" stroke="currentColor" stroke-width="0.8"/>
            <line x1="96" y1="96" x2="148" y2="96" stroke="currentColor" stroke-width="0.8"/>
            <path d="M12 148 A84 84 0 0 1 96 64 A52 52 0 0 1 148 116" stroke="currentColor" stroke-width="1"/>
        </svg>`,
    lattice: `
        <svg viewBox="0 0 160 160" fill="none" aria-hidden="true">
            <path d="M0 40 L160 40 M0 80 L160 80 M0 120 L160 120" stroke="currentColor" stroke-width="0.7"/>
            <path d="M40 0 L40 160 M80 0 L80 160 M120 0 L120 160" stroke="currentColor" stroke-width="0.7"/>
            <polygon points="80,20 140,80 80,140 20,80" stroke="currentColor" stroke-width="0.9"/>
            <polygon points="80,44 116,80 80,116 44,80" stroke="currentColor" stroke-width="0.8" stroke-dasharray="3 2"/>
        </svg>`,
    seal: `
        <svg viewBox="0 0 160 160" fill="none" aria-hidden="true">
            <polygon points="80,14 102,58 146,80 102,102 80,146 58,102 14,80 58,58" stroke="currentColor" stroke-width="0.9"/>
            <circle cx="80" cy="80" r="32" stroke="currentColor" stroke-width="0.8"/>
            <circle cx="80" cy="80" r="6" stroke="currentColor" stroke-width="1"/>
        </svg>`,
};

export function initVectorMotifs() {
    const targets = document.querySelectorAll('[data-motif]');
    for (const el of targets) {
        const key = el.getAttribute('data-motif');
        const svg = MOTIFS[key];
        if (!svg || el.querySelector('.motif-layer')) continue;

        const layer = document.createElement('div');
        layer.className = 'motif-layer';
        layer.innerHTML = svg;
        el.appendChild(layer);
    }
}
