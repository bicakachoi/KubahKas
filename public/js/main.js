import { initLedgerForm } from './modules/ledger-form.js';
import { initCalculatorLive } from './modules/calculator-live.js';
import { initReportExport } from './modules/report-export.js';

function initConfirmations() {
    const confirmElements = document.querySelectorAll('[data-confirm]');
    for (const el of confirmElements) {
        if (el.tagName === 'FORM') {
            el.addEventListener('submit', (event) => {
                if (!window.confirm(el.dataset.confirm || 'Lanjutkan tindakan ini?')) {
                    event.preventDefault();
                }
            });
        } else {
            el.addEventListener('click', (event) => {
                if (!window.confirm(el.dataset.confirm || 'Lanjutkan tindakan ini?')) {
                    event.preventDefault();
                }
            });
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    initConfirmations();
    initLedgerForm();
    initCalculatorLive();
    initReportExport();
});
