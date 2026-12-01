/**
 * cashflowChart.js — Pure Inline SVG Interactive Cashflow & Fund Ratio Visualizer
 * Zero third-party chart libraries
 */

import { formatIdr } from '../core/formatters.js';

export function initCashflowCharts() {
    const containers = document.querySelectorAll('[data-cashflow-chart]');
    for (const wrap of containers) {
        const income = Number(wrap.dataset.income || 0);
        const expense = Number(wrap.dataset.expense || 0);
        const net = income - expense;
        const maxVal = Math.max(income, expense, 1);

        const bars = [
            { label: 'INFLOW', value: income, color: 'var(--status-success)' },
            { label: 'OUTFLOW', value: expense, color: 'var(--status-danger)' },
            { label: 'NET', value: Math.abs(net), raw: net, color: 'var(--accent-primary)' },
        ];

        const w = 420;
        const h = 136;
        const padX = 28;
        const baseY = 104;
        const maxBarH = 74;
        const barW = 74;
        const gap = 52;

        const svgBars = bars.map((b, i) => {
            const x = padX + i * (barW + gap);
            const barH = Math.max(4, Math.round((b.value / maxVal) * maxBarH));
            const y = baseY - barH;
            const displayVal = b.raw !== undefined ? b.raw : b.value;
            return `
                <g class="chart-bar-group" data-bar-label="${b.label}" data-bar-val="${displayVal}" style="cursor: pointer;">
                    <rect x="${x}" y="${y}" width="${barW}" height="${barH}" rx="2" fill="${b.color}" opacity="0.88" />
                    <text x="${x + barW / 2}" y="124" text-anchor="middle" fill="var(--text-muted)" font-family="var(--font-mono)" font-size="10">${b.label}</text>
                </g>
            `;
        }).join('');

        wrap.innerHTML = `
            <div class="chart-tooltip" data-chart-tooltip></div>
            <svg viewBox="0 0 ${w} ${h}" width="100%" height="auto" role="img" aria-label="Cashflow Pulse Chart">
                <line x1="12" y1="${baseY}" x2="${w - 12}" y2="${baseY}" stroke="var(--border-strong)" stroke-width="1" />
                <line x1="12" y1="${baseY - maxBarH / 2}" x2="${w - 12}" y2="${baseY - maxBarH / 2}" stroke="var(--border-faint)" stroke-width="1" stroke-dasharray="3 3" />
                ${svgBars}
            </svg>
        `;

        const tooltip = wrap.querySelector('[data-chart-tooltip]');
        const groups = wrap.querySelectorAll('.chart-bar-group');
        for (const g of groups) {
            const show = (e) => {
                if (!tooltip) return;
                const rect = wrap.getBoundingClientRect();
                const x = (e.clientX || rect.left + rect.width / 2) - rect.left;
                const y = (e.clientY || rect.top + 40) - rect.top;
                const val = Number(g.dataset.barVal || 0);
                tooltip.textContent = `${g.dataset.barLabel}: ${formatIdr(val)}`;
                tooltip.style.left = `${x}px`;
                tooltip.style.top = `${y}px`;
                tooltip.classList.add('is-visible');
            };
            g.addEventListener('mousemove', show);
            g.addEventListener('mouseenter', show);
            g.addEventListener('mouseleave', () => tooltip?.classList.remove('is-visible'));
        }
    }
}
