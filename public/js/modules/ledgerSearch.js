/**
 * ledgerSearch.js — Instant Search, 1-Click Segmented Filters, Dual View & Slide-Over Inspector
 */

import { smoothScroller } from '../core/smoothScroller.js?v=20261227';

export function initLedgerSearch() {
    const input = document.querySelector('[data-ledger-search]');
    const table = document.querySelector('#mainLedgerTable') || document.querySelector('[data-ledger-table]');
    const counter = document.querySelector('[data-ledger-count]');
    const cardsContainer = document.querySelector('[data-ledger-cards]');

    const rows = table ? Array.from(table.querySelectorAll('tbody tr[data-search-row]')) : [];
    const cards = cardsContainer ? Array.from(cardsContainer.querySelectorAll('[data-search-card]')) : [];

    if (input && table) {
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

        // Keyboard shortcut '/' to focus instant search
        document.addEventListener('keydown', (e) => {
            if (e.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName || '')) {
                e.preventDefault();
                input.focus();
            }
        });
    }

    // 1-Click Segmented Filter Pills, Fund Matrix & Timeline Horizon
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

        const fundInput = filterForm.querySelector('#f_fund');
        for (const fBtn of filterForm.querySelectorAll('[data-fund-pill]')) {
            fBtn.addEventListener('click', () => {
                if (!fundInput) return;
                fundInput.value = fBtn.dataset.fundPill || '0';
                filterForm.submit();
            });
        }

        const fromInput = filterForm.querySelector('#f_from');
        const toInput = filterForm.querySelector('#f_to');
        const months = ['JAN', 'FEB', 'MAR', 'APR', 'MEI', 'JUN', 'JUL', 'AGU', 'SEP', 'OKT', 'NOV', 'DES'];
        const fmtDate = (iso) => {
            if (!iso) return null;
            const [y, m, d] = iso.split('-').map(Number);
            return `${String(d).padStart(2, '0')} ${months[(m || 1) - 1]} ${y}`;
        };

        const syncHorizon = () => {
            const fOut = filterForm.querySelector('[data-ledger-date-readout="from"]');
            const tOut = filterForm.querySelector('[data-ledger-date-readout="to"]');
            const spanOut = filterForm.querySelector('[data-ledger-date-span]');
            if (fOut) fOut.textContent = fmtDate(fromInput?.value) || 'AWAL';
            if (tOut) tOut.textContent = fmtDate(toInput?.value) || 'SEKARANG';
            if (spanOut) {
                if (fromInput?.value && toInput?.value) {
                    const days = Math.max(1, Math.round((new Date(toInput.value) - new Date(fromInput.value)) / 86400000) + 1);
                    spanOut.textContent = `${days} HARI`;
                } else if (fromInput?.value || toInput?.value) {
                    spanOut.textContent = 'CUSTOM';
                } else {
                    spanOut.textContent = 'ALL TIME';
                }
            }
        };

        for (const tBtn of filterForm.querySelectorAll('[data-ledger-date-trigger]')) {
            tBtn.addEventListener('click', () => {
                const target = tBtn.dataset.ledgerDateTrigger === 'from' ? fromInput : toInput;
                if (!target) return;
                if (typeof target.showPicker === 'function') {
                    target.showPicker();
                } else {
                    target.focus();
                    target.click();
                }
            });
        }

        fromInput?.addEventListener('change', () => {
            syncHorizon();
            filterForm.submit();
        });
        toInput?.addEventListener('change', () => {
            syncHorizon();
            filterForm.submit();
        });

        for (const pBtn of filterForm.querySelectorAll('[data-ledger-preset]')) {
            pBtn.addEventListener('click', () => {
                if (!fromInput || !toInput) return;
                const mode = pBtn.dataset.ledgerPreset;
                const today = new Date();
                const toIso = (d) => d.toISOString().slice(0, 10);
                if (mode === '7d') {
                    const start = new Date(today);
                    start.setDate(today.getDate() - 6);
                    fromInput.value = toIso(start);
                    toInput.value = toIso(today);
                } else if (mode === '30d') {
                    const start = new Date(today);
                    start.setDate(today.getDate() - 29);
                    fromInput.value = toIso(start);
                    toInput.value = toIso(today);
                } else if (mode === 'month') {
                    fromInput.value = toIso(new Date(today.getFullYear(), today.getMonth(), 1));
                    toInput.value = toIso(today);
                }
                syncHorizon();
                filterForm.submit();
            });
        }

        syncHorizon();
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

    // Slide-Over Transaction & Receipt Inspector Drawer
    const txDrawer = document.querySelector('[data-tx-drawer]');
    const txBackdrop = document.querySelector('[data-tx-backdrop]');
    const txClose = document.querySelector('[data-tx-close]');
    if (txDrawer && txBackdrop && rows.length) {
        const setTxt = (attr, val) => {
            const el = txDrawer.querySelector(`[data-ins-${attr}]`);
            if (el) el.textContent = val;
        };

        const openInspector = (rowEl) => {
            if (!rowEl) return;
            setTxt('number', `${rowEl.dataset.txNumber || 'TX'} // INSPECTOR`);
            setTxt('amount', rowEl.dataset.txAmount || 'Rp 0');
            setTxt('status', (rowEl.dataset.txStatus || '-').toUpperCase());
            setTxt('date', rowEl.dataset.txDate || '-');
            setTxt('fund', rowEl.dataset.txFund || '-');
            setTxt('account', rowEl.dataset.txAccount || '-');
            setTxt('cat', rowEl.dataset.txCat || 'TRANSAKSI');
            setTxt('desc', rowEl.dataset.txDesc || '-');
            setTxt('actor', `DICATAT OLEH: ${rowEl.dataset.txActor || '-'}`);

            const rBox = txDrawer.querySelector('[data-ins-receipt-box]');
            const rImg = txDrawer.querySelector('[data-ins-receipt-img]');
            const rLink = txDrawer.querySelector('[data-ins-receipt-link]');
            const receiptUrl = rowEl.dataset.txReceipt || '';
            if (rBox && rImg && rLink) {
                if (receiptUrl) {
                    rBox.classList.remove('is-hidden');
                    rImg.src = receiptUrl;
                    rImg.classList.remove('is-hidden');
                    rImg.onerror = () => rImg.classList.add('is-hidden');
                    rLink.href = receiptUrl;
                } else {
                    rBox.classList.add('is-hidden');
                }
            }

            txDrawer.classList.add('is-open');
            txBackdrop.classList.add('is-open');
            smoothScroller.lock();
        };

        const closeInspector = () => {
            txDrawer.classList.remove('is-open');
            txBackdrop.classList.remove('is-open');
            smoothScroller.unlock();
        };

        rows.forEach((row, idx) => {
            row.addEventListener('click', (e) => {
                if (e.target.closest('button, a, form, input')) return;
                openInspector(row);
            });
            if (cards[idx]) {
                cards[idx].addEventListener('click', (e) => {
                    if (e.target.closest('button, a, form, input')) return;
                    openInspector(row);
                });
            }
        });

        txClose?.addEventListener('click', closeInspector);
        txBackdrop.addEventListener('click', closeInspector);
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && txDrawer.classList.contains('is-open')) {
                closeInspector();
            }
        });
    }
}
