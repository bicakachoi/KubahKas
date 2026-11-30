import { formatIdr } from '../core/formatters.js';

export function initCalculatorLive() {
    const calcBox = document.getElementById('denomCalculator');
    const totalOut = document.getElementById('denomTotalOutput');
    const applyBtn = document.getElementById('applyDenomBtn');
    const physicalInput = document.getElementById('physical_cash_counted');
    const bankInput = document.getElementById('bank_statement_balance');
    const systemTotalEl = document.getElementById('systemTotalValue');
    const diffEl = document.getElementById('reconcileDiffPreview');

    let countedTotal = 0;

    const updateDiff = () => {
        if (!physicalInput || !bankInput || !systemTotalEl || !diffEl) {
            return;
        }
        const physical = Number.parseInt(physicalInput.value || '0', 10) || 0;
        const bank = Number.parseInt(bankInput.value || '0', 10) || 0;
        const sysTotal = Number.parseInt(systemTotalEl.dataset.value || '0', 10) || 0;
        const diff = physical + bank - sysTotal;
        diffEl.textContent = formatIdr(diff);
        diffEl.classList.toggle('text-expense', diff < 0);
        diffEl.classList.toggle('text-income', diff === 0);
    };

    if (calcBox && totalOut) {
        const denomInputs = calcBox.querySelectorAll('.denom-input');
        const recomputeDenom = () => {
            countedTotal = 0;
            for (const input of denomInputs) {
                const denom = Number.parseInt(input.dataset.denom || '0', 10) || 0;
                const qty = Math.max(0, Number.parseInt(input.value || '0', 10) || 0);
                countedTotal += denom * qty;
            }
            totalOut.textContent = formatIdr(countedTotal);
        };

        for (const input of denomInputs) {
            input.addEventListener('input', recomputeDenom);
        }
        recomputeDenom();
    }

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
}
