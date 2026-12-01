/**
 * publicBoard.js — Interactive SVG Fund Donut, Zakat/Infaq Calculator, & Mutation Explorer
 * Pure Vanilla JS ES Module (zero third-party bloatware)
 */

import { formatIdr, parseDigits } from '../core/formatters.js';

const PALETTE = [
    'var(--accent-primary)',
    'var(--accent-secondary)',
    'var(--status-success)',
    '#6B8A7A',
    '#9E8B70',
];

function initFundDonut() {
    const wrap = document.querySelector('[data-fund-donut]');
    if (!wrap) return;

    let items = [];
    try {
        items = JSON.parse(wrap.dataset.funds || '[]');
    } catch {
        items = [];
    }

    const total = items.reduce((acc, f) => acc + Math.max(0, Number(f.balance || 0)), 0);
    const svgSlot = wrap.querySelector('[data-donut-svg]');
    const legendSlot = wrap.querySelector('[data-donut-legend]');
    const centerName = wrap.querySelector('[data-donut-name]');
    const centerVal = wrap.querySelector('[data-donut-val]');
    const centerPct = wrap.querySelector('[data-donut-pct]');

    const setCenter = (name, val, pct) => {
        if (centerName) centerName.textContent = name;
        if (centerVal) centerVal.textContent = formatIdr(val);
        if (centerPct) centerPct.textContent = pct;
    };

    setCenter('TOTAL KAS', total, '100%');

    const r = 58;
    const circ = 2 * Math.PI * r;
    let offset = 0;

    if (total <= 0) {
        if (svgSlot) {
            svgSlot.innerHTML = `
                <svg viewBox="0 0 160 160" width="160" height="160" aria-label="Proporsi Dana">
                    <circle cx="80" cy="80" r="${r}" fill="none" stroke="var(--border-strong)" stroke-width="18" stroke-dasharray="4 4"/>
                </svg>
            `;
        }
        return;
    }

    const arcs = items.map((f, idx) => {
        const val = Math.max(0, Number(f.balance || 0));
        const ratio = val / total;
        const len = ratio * circ;
        const pct = (ratio * 100).toFixed(1);
        const color = PALETTE[idx % PALETTE.length];
        const dashArray = `${len.toFixed(2)} ${(circ - len).toFixed(2)}`;
        const dashOffset = (-offset).toFixed(2);
        offset += len;
        return { ...f, val, pct, color, dashArray, dashOffset, idx };
    });

    if (svgSlot) {
        svgSlot.innerHTML = `
            <svg viewBox="0 0 160 160" width="160" height="160" style="transform: rotate(-90deg);" role="img" aria-label="Grafik Proporsi Kantong Dana">
                ${arcs.map((a) => `
                    <circle
                        cx="80" cy="80" r="${r}"
                        fill="none"
                        stroke="${a.color}"
                        stroke-width="18"
                        stroke-dasharray="${a.dashArray}"
                        stroke-dashoffset="${a.dashOffset}"
                        data-slice-idx="${a.idx}"
                        style="cursor: pointer; transition: opacity 150ms ease, stroke-width 150ms ease;"
                    />
                `).join('')}
            </svg>
        `;
    }

    if (legendSlot) {
        legendSlot.innerHTML = arcs.map((a) => `
            <button type="button" class="donut-legend-row" data-slice-idx="${a.idx}">
                <span class="donut-dot" style="background: ${a.color};"></span>
                <span class="donut-legend-name">${a.name}</span>
                <span class="mono tabular-nums card-tag">${a.pct}%</span>
            </button>
        `).join('');
    }

    const highlight = (idx) => {
        const a = arcs.find((x) => x.idx === idx);
        if (!a) return;
        setCenter(a.name.toUpperCase(), a.val, `${a.pct}%`);
        for (const c of wrap.querySelectorAll('circle[data-slice-idx]')) {
            const match = Number(c.dataset.sliceIdx) === idx;
            c.style.opacity = match ? '1' : '0.35';
            c.setAttribute('stroke-width', match ? '22' : '18');
        }
    };

    const resetHighlight = () => {
        setCenter('TOTAL KAS', total, '100%');
        for (const c of wrap.querySelectorAll('circle[data-slice-idx]')) {
            c.style.opacity = '1';
            c.setAttribute('stroke-width', '18');
        }
    };

    for (const el of wrap.querySelectorAll('[data-slice-idx]')) {
        const idx = Number(el.dataset.sliceIdx);
        el.addEventListener('mouseenter', () => highlight(idx));
        el.addEventListener('click', () => highlight(idx));
    }
    wrap.addEventListener('mouseleave', resetHighlight);
}

function initZakatCalculator() {
    const box = document.querySelector('[data-zakat-calc]');
    if (!box) return;

    const input = box.querySelector('[data-zakat-input]');
    const outZakat = box.querySelector('[data-zakat-out]');
    const outInfaq5 = box.querySelector('[data-infaq5-out]');
    const rateBtns = box.querySelectorAll('[data-zakat-rate]');
    let activeRate = 0.025;

    const update = () => {
        const base = parseDigits(input?.value || '');
        const zakatVal = Math.round(base * activeRate);
        const infaqVal = Math.round(base * 0.05);
        if (outZakat) outZakat.textContent = formatIdr(zakatVal);
        if (outInfaq5) outInfaq5.textContent = formatIdr(infaqVal);
    };

    input?.addEventListener('input', update);

    for (const qBtn of box.querySelectorAll('[data-zakat-preset]')) {
        qBtn.addEventListener('click', () => {
            if (!input) return;
            input.value = qBtn.dataset.zakatPreset || '0';
            update();
        });
    }

    for (const rBtn of rateBtns) {
        rBtn.addEventListener('click', () => {
            for (const b of rateBtns) b.classList.toggle('is-active', b === rBtn);
            activeRate = Number(rBtn.dataset.zakatRate || 0.025);
            update();
        });
    }

    update();
}

function initPublicMutationExplorer() {
    const explorer = document.querySelector('[data-public-explorer]');
    if (!explorer) return;

    const tabBtns = explorer.querySelectorAll('[data-pub-tab]');
    const searchInput = explorer.querySelector('[data-pub-search]');
    const rows = Array.from(explorer.querySelectorAll('tbody tr[data-pub-type]'));
    const countEl = explorer.querySelector('[data-pub-count]');
    let currentTab = 'all';

    const filter = () => {
        const q = (searchInput?.value || '').trim().toLowerCase();
        let visible = 0;
        for (const r of rows) {
            const typeOk = currentTab === 'all' || r.dataset.pubType === currentTab;
            const textOk = q === '' || r.textContent.toLowerCase().includes(q);
            const show = typeOk && textOk;
            r.style.display = show ? '' : 'none';
            if (show) visible += 1;
        }
        if (countEl) countEl.textContent = `${visible} MUTASI`;
    };

    for (const btn of tabBtns) {
        btn.addEventListener('click', () => {
            currentTab = btn.dataset.pubTab || 'all';
            for (const b of tabBtns) b.classList.toggle('is-active', b === btn);
            filter();
        });
    }

    searchInput?.addEventListener('input', filter);
    filter();
}

export function initPublicBoard() {
    initFundDonut();
    initZakatCalculator();
    initPublicMutationExplorer();
}
