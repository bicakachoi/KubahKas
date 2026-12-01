/**
 * ledgerSearch.js — Instant Client-Side Search, 1-Click Segmented Filters & Dual View
 */

export function initLedgerSearch() {
    const input = document.querySelector('[data-ledger-search]');
    const table = document.querySelector('#mainLedgerTable') || document.querySelector('[data-ledger-table]');
    const counter = document.querySelector('[data-ledger-count]');
    const cardsContainer = document.querySelector('[data-ledger-cards]');

    if (input && table) {
        const rows = Array.from(table.querySelectorAll('tbody tr[data-search-row]'));
        const cards = cardsContainer ? Array.from(cardsContainer.querySelectorAll('[data-search-card]')) : [];
        const total = rows.length;

        const update = () => {
            const q = input.value.trim().toLowerCase();
            let visible = 0;
            rows.forEach((row, idx) => {
                const text = row.textContent.toLowerCase();
                const match = q === '' || text.includes(q);
                row.style.display = match ? '' : 'none';
                if (cards[idx]) cards[idx].style.display = match ? '' : 'none';
                if (match) visible += 1;
            });
            if (counter) {
                counter.textContent = `${visible} / ${total} ROWS`;
            }
        };

        input.addEventListener('input', update);
        update();
    }

    // 1-Click Segmented Filter Pills
    const filterForm = document.querySelector('[data-ledger-filter-form]');
    if (filterForm) {
        for (const btn of document.querySelectorAll('[data-seg-field]')) {
            btn.addEventListener('click', () => {
                const field = btn.dataset.segField;
                const val = btn.dataset.segValue ?? '';
                const targetInput = filterForm.querySelector(`[name="${field}"]`);
                if (targetInput) {
                    targetInput.value = val;
                    filterForm.submit();
                }
            });
        }
    }

    // Collapsible Advanced Filter Drawer
    const drawerToggle = document.querySelector('[data-filter-drawer-toggle]');
    const drawer = document.querySelector('[data-filter-drawer]');
    if (drawerToggle && drawer) {
        drawerToggle.addEventListener('click', () => {
            const hidden = drawer.classList.toggle('is-hidden');
            drawerToggle.setAttribute('aria-expanded', String(!hidden));
        });
    }

    // Dual View Switcher (Table vs Abstract Cards)
    const tableWrap = document.querySelector('[data-ledger-table-wrap]');
    const viewBtns = document.querySelectorAll('[data-view-mode]');
    if (tableWrap && cardsContainer && viewBtns.length) {
        for (const btn of viewBtns) {
            btn.addEventListener('click', () => {
                const mode = btn.dataset.viewMode;
                for (const b of viewBtns) b.classList.toggle('is-active', b === btn);
                tableWrap.classList.toggle('is-hidden', mode === 'cards');
                cardsContainer.classList.toggle('is-hidden', mode !== 'cards');
            });
        }
    }
}
