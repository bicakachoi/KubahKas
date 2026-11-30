import { formatIdr, parseDigits } from '../core/formatters.js';

export function initLedgerForm() {
    const form = document.getElementById('ledgerForm');
    if (!form) {
        return;
    }

    const typeSelect = form.querySelector('#tx_type');
    const categoryGroup = form.querySelector('[data-role="category-group"]');
    const categorySelect = form.querySelector('#category_id');
    const fundSelect = form.querySelector('#fund_id');
    const targetAccountGroup = form.querySelector('[data-role="target-account-group"]');
    const targetAccountSelect = form.querySelector('#target_account_id');
    const sourceLabel = form.querySelector('[data-role="source-account-label"]');
    const amountInput = form.querySelector('[data-currency-input]');
    const amountPreview = form.querySelector('[data-role="currency-preview"]');

    const syncTypeMode = () => {
        const mode = typeSelect.value;
        const isTransfer = mode === 'transfer';

        categoryGroup.classList.toggle('is-hidden', isTransfer);
        targetAccountGroup.classList.toggle('is-hidden', !isTransfer);
        categorySelect.required = !isTransfer;
        targetAccountSelect.required = isTransfer;
        sourceLabel.textContent = isTransfer ? 'Akun Sumber (Asal Dana)' : 'Akun Kas / Rekening';

        for (const option of categorySelect.options) {
            if (!option.value) {
                continue;
            }
            const matches = option.dataset.txType === mode;
            option.hidden = !matches;
            option.disabled = !matches;
        }

        const selectedOpt = categorySelect.selectedOptions[0];
        if (selectedOpt && selectedOpt.disabled) {
            categorySelect.value = '';
        }
    };

    const syncDefaultFund = () => {
        const selected = categorySelect.selectedOptions[0];
        if (!selected) {
            return;
        }
        const defaultFund = selected.dataset.defaultFund;
        if (defaultFund && defaultFund !== '0') {
            fundSelect.value = defaultFund;
        }
    };

    const syncAmountPreview = () => {
        if (!amountInput || !amountPreview) {
            return;
        }
        const digits = parseDigits(amountInput.value);
        amountPreview.textContent = formatIdr(digits);
    };

    typeSelect.addEventListener('change', syncTypeMode);
    categorySelect.addEventListener('change', syncDefaultFund);
    if (amountInput) {
        amountInput.addEventListener('input', syncAmountPreview);
        syncAmountPreview();
    }

    syncTypeMode();
}
