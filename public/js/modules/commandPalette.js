/**
 * commandPalette.js — Minimalist Architectural Command Palette (Ctrl+K / Cmd+K)
 * Zero-dependency keyboard-first navigation & quick actions
 */

import { smoothScroller } from '../core/smoothScroller.js?v=20261227';
import { applyLanguage } from '../core/i18nEngine.js';

const COMMANDS = [
    { group: 'NAVIGATE', code: '01', label: 'Dashboard Ringkasan', hint: '/', action: () => { window.location.href = '/'; } },
    { group: 'NAVIGATE', code: '02', label: 'Buku Besar Transaksi', hint: '/transactions', action: () => { window.location.href = '/transactions'; } },
    { group: 'NAVIGATE', code: '02.1', label: 'Catat Transaksi Baru', hint: '/transactions/new', action: () => { window.location.href = '/transactions/new'; } },
    { group: 'NAVIGATE', code: '03', label: 'Kalkulasi & Tutup Buku', hint: '/calculations', action: () => { window.location.href = '/calculations'; } },
    { group: 'NAVIGATE', code: '04', label: 'Buletin Keuangan Jumat', hint: '/reports', action: () => { window.location.href = '/reports'; } },
    { group: 'NAVIGATE', code: '05', label: 'Papan Transparansi Jamaah', hint: '/transparansi', action: () => { window.location.href = '/transparansi'; } },
    { group: 'ACTION', code: '+IN', label: 'Catat Kas Masuk (Infaq / Donasi)', hint: 'ENTRY', action: () => { window.location.href = '/transactions/new?type=income'; } },
    { group: 'ACTION', code: '-OUT', label: 'Catat Kas Keluar (Operasional)', hint: 'ENTRY', action: () => { window.location.href = '/transactions/new?type=expense'; } },
    { group: 'ACTION', code: 'TRF', label: 'Transfer Antar Akun Kas', hint: 'ENTRY', action: () => { window.location.href = '/transactions/new?type=transfer'; } },
    { group: 'ACTION', code: 'THM', label: 'Ganti Tema (Limestone / Obsidian)', hint: 'WAVE', action: () => { document.querySelector('[data-theme-toggle]')?.click(); } },
    { group: 'LANG', code: 'ID', label: 'Bahasa Indonesia (ID)', hint: 'I18N', action: () => applyLanguage('id') },
    { group: 'LANG', code: 'EN', label: 'English (EN)', hint: 'I18N', action: () => applyLanguage('en') },
    { group: 'LANG', code: 'ZH', label: 'Mandarin / 简体中文 (ZH)', hint: 'I18N', action: () => applyLanguage('zh') },
    { group: 'LANG', code: 'JA', label: 'Japanese / 日本語 (JA)', hint: 'I18N', action: () => applyLanguage('ja') },
    { group: 'LANG', code: 'DE', label: 'Deutsch (DE)', hint: 'I18N', action: () => applyLanguage('de') },
];

export function initCommandPalette() {
    const backdrop = document.createElement('div');
    backdrop.className = 'cmd-backdrop no-print';
    backdrop.setAttribute('aria-hidden', 'true');
    backdrop.innerHTML = `
        <div class="cmd-palette reticle-frame" role="dialog" aria-modal="true" aria-label="Command Palette">
            <div class="cmd-head">
                <span class="section-index-pill">CMD // PALETTE</span>
                <input type="text" class="cmd-input" placeholder="Ketik perintah, halaman, atau bahasa... (Esc tutup)" autocomplete="off" />
                <span class="mono card-tag">ESC</span>
            </div>
            <div class="cmd-list" role="listbox"></div>
        </div>
    `;
    document.body.appendChild(backdrop);

    const input = backdrop.querySelector('.cmd-input');
    const listEl = backdrop.querySelector('.cmd-list');
    let filtered = [...COMMANDS];
    let activeIdx = 0;

    const render = () => {
        if (filtered.length === 0) {
            listEl.innerHTML = '<div class="cmd-empty mono">NO MATCHING COMMANDS</div>';
            return;
        }
        listEl.innerHTML = filtered.map((cmd, idx) => `
            <button type="button" class="cmd-item ${idx === activeIdx ? 'is-active' : ''}" data-cmd-idx="${idx}" role="option" aria-selected="${idx === activeIdx}">
                <span class="cmd-item-left">
                    <span class="nav-index">${cmd.code}</span>
                    <span>${cmd.label}</span>
                </span>
                <span class="mono card-tag">${cmd.hint}</span>
            </button>
        `).join('');
        listEl.querySelector('.cmd-item.is-active')?.scrollIntoView({ block: 'nearest' });
    };

    const open = () => {
        filtered = [...COMMANDS];
        activeIdx = 0;
        input.value = '';
        render();
        backdrop.classList.add('is-open');
        backdrop.setAttribute('aria-hidden', 'false');
        smoothScroller.lock();
        requestAnimationFrame(() => input.focus());
    };

    const close = () => {
        backdrop.classList.remove('is-open');
        backdrop.setAttribute('aria-hidden', 'true');
        smoothScroller.unlock();
    };

    const execute = (idx) => {
        const item = filtered[idx];
        if (!item) return;
        close();
        item.action();
    };

    input.addEventListener('input', () => {
        const q = input.value.trim().toLowerCase();
        filtered = COMMANDS.filter((c) =>
            c.label.toLowerCase().includes(q) ||
            c.code.toLowerCase().includes(q) ||
            c.hint.toLowerCase().includes(q)
        );
        activeIdx = 0;
        render();
    });

    input.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowDown') {
            e.preventDefault();
            if (filtered.length) activeIdx = (activeIdx + 1) % filtered.length;
            render();
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            if (filtered.length) activeIdx = (activeIdx - 1 + filtered.length) % filtered.length;
            render();
        } else if (e.key === 'Enter') {
            e.preventDefault();
            execute(activeIdx);
        } else if (e.key === 'Escape') {
            e.preventDefault();
            close();
        }
    });

    listEl.addEventListener('click', (e) => {
        const btn = e.target.closest('[data-cmd-idx]');
        if (btn) execute(Number(btn.dataset.cmdIdx));
    });

    backdrop.addEventListener('click', (e) => {
        if (e.target === backdrop) close();
    });

    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            if (backdrop.classList.contains('is-open')) {
                close();
            } else {
                open();
            }
        }
    });

    for (const trigger of document.querySelectorAll('[data-cmd-trigger]')) {
        trigger.addEventListener('click', open);
    }
}
