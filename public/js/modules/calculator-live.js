import { formatIdr } from '../core/formatters.js';

export function initCalculatorLive() {
    const calcBox = document.getElementById('denomCalculator');
    const totalOut = document.getElementById('denomTotalOutput');
    const applyBtn = document.getElementById('applyDenomBtn');
    const resetBtn = document.getElementById('resetDenomBtn');
    const physicalInput = document.getElementById('physical_cash_counted');
    const bankInput = document.getElementById('bank_statement_balance');
    const systemTotalEl = document.getElementById('systemTotalValue');
    const diffEl = document.getElementById('reconcileDiffPreview');
    const eqStatusEl = document.querySelector('[data-eq-status]');
    const eqMarkerEl = document.querySelector('[data-eq-marker]');

    let countedTotal = 0;

    const updateDiff = () => {
        if (!physicalInput || !bankInput || !systemTotalEl || !diffEl) return;
        const physical = Number.parseInt(physicalInput.value || '0', 10) || 0;
        const bank = Number.parseInt(bankInput.value || '0', 10) || 0;
        const sysTotal = Number.parseInt(systemTotalEl.dataset.value || '0', 10) || 0;
        const diff = physical + bank - sysTotal;

        diffEl.textContent = formatIdr(diff);
        diffEl.classList.toggle('text-danger', diff < 0);
        diffEl.classList.toggle('text-success', diff === 0);

        if (eqStatusEl) {
            if (diff === 0) {
                eqStatusEl.textContent = 'BALANCED // COCOK';
                eqStatusEl.className = 'badge badge-approved';
            } else if (diff > 0) {
                eqStatusEl.textContent = 'SURPLUS // LEBIH';
                eqStatusEl.className = 'badge badge-pending';
            } else {
                eqStatusEl.textContent = 'SHORTAGE // KURANG';
                eqStatusEl.className = 'badge badge-rejected';
            }
        }

        if (eqMarkerEl) {
            const scale = Math.max(sysTotal, 100000);
            const ratio = Math.max(-1, Math.min(1, diff / scale));
            const leftPct = 50 + ratio * 44;
            eqMarkerEl.style.left = `calc(${leftPct.toFixed(1)}% - 7px)`;
            eqMarkerEl.style.background = diff === 0
                ? 'var(--status-success)'
                : diff > 0
                    ? 'var(--status-warning)'
                    : 'var(--status-danger)';
        }
    };

    const recomputeDenom = () => {
        if (!calcBox || !totalOut) return;
        const denomInputs = calcBox.querySelectorAll('.denom-input');
        countedTotal = 0;
        for (const input of denomInputs) {
            const denom = Number.parseInt(input.dataset.denom || '0', 10) || 0;
            const qty = Math.max(0, Number.parseInt(input.value || '0', 10) || 0);
            const sub = denom * qty;
            countedTotal += sub;

            const tile = input.closest('.denom-tile');
            if (tile) {
                tile.classList.toggle('has-qty', qty > 0);
                const subEl = tile.querySelector('[data-denom-sub]');
                if (subEl) subEl.textContent = formatIdr(sub);
            }
        }
        totalOut.textContent = formatIdr(countedTotal);
    };

    if (calcBox && totalOut) {
        const denomInputs = calcBox.querySelectorAll('.denom-input');
        for (const input of denomInputs) {
            input.addEventListener('input', recomputeDenom);
        }

        for (const btn of calcBox.querySelectorAll('[data-step]')) {
            btn.addEventListener('click', () => {
                const tile = btn.closest('.denom-tile');
                const input = tile?.querySelector('.denom-input');
                if (!input) return;
                const delta = Number.parseInt(btn.dataset.step || '0', 10);
                const next = Math.max(0, (Number.parseInt(input.value || '0', 10) || 0) + delta);
                input.value = String(next);
                recomputeDenom();
            });
        }
        recomputeDenom();
    }

    resetBtn?.addEventListener('click', () => {
        if (!calcBox) return;
        for (const input of calcBox.querySelectorAll('.denom-input')) {
            input.value = '0';
        }
        recomputeDenom();
    });

    if (applyBtn && physicalInput) {
        applyBtn.addEventListener('click', () => {
            physicalInput.value = String(countedTotal);
            updateDiff();
        });
    }

    if (physicalInput && bankInput) {
        physicalInput.addEventListener('input', updateDiff);
        bankInput.addEventListener('input', updateDiff);
        updateDiff();
    }

    // Abstract Interactive Period Chronology Selector
    const periodForm = document.getElementById('periodFilterForm');
    const periodInput = document.getElementById('period');
    const periodStrip = document.querySelector('[data-period-strip]');
    const periodReadout = document.querySelector('[data-period-readout]');
    const periodCustomBtn = document.querySelector('[data-period-custom]');

    if (periodForm && periodInput && periodStrip) {
        const monthsFull = ['JANUARI', 'FEBRUARI', 'MARET', 'APRIL', 'MEI', 'JUNI', 'JULI', 'AGUSTUS', 'SEPTEMBER', 'OKTOBER', 'NOVEMBER', 'DESEMBER'];
        const monthsShort = ['JAN', 'FEB', 'MAR', 'APR', 'MEI', 'JUN', 'JUL', 'AGU', 'SEP', 'OKT', 'NOV', 'DES'];
        const [selY, selM] = (periodInput.value || new Date().toISOString().slice(0, 7)).split('-').map(Number);

        if (periodReadout) {
            periodReadout.textContent = `${monthsFull[(selM || 1) - 1]} // ${selY}`;
        }

        const nodes = [];
        for (let offset = -3; offset <= 1; offset++) {
            const dt = new Date(selY, (selM || 1) - 1 + offset, 1);
            const ym = `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, '0')}`;
            const isSel = ym === periodInput.value;
            nodes.push(`
                <button type="button" class="timeline-node ${isSel ? 'is-active' : ''}" data-period-ym="${ym}">
                    <span class="timeline-node-day">${dt.getFullYear()}</span>
                    <span class="timeline-node-date">${monthsShort[dt.getMonth()]}</span>
                </button>
            `);
        }
        periodStrip.innerHTML = nodes.join('');

        periodStrip.addEventListener('click', (e) => {
            const btn = e.target.closest('[data-period-ym]');
            if (!btn) return;
            periodInput.value = btn.dataset.periodYm;
            periodForm.submit();
        });

        periodCustomBtn?.addEventListener('click', () => {
            if (typeof periodInput.showPicker === 'function') {
                periodInput.showPicker();
            } else {
                periodInput.focus();
                periodInput.click();
            }
        });

        periodInput.addEventListener('change', () => periodForm.submit());
    }
}
