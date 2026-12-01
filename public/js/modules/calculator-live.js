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

    // Scalable Paginated Audit Log Manager
    const auditWidget = document.querySelector('[data-audit-widget]');
    if (auditWidget) {
        const searchInput = auditWidget.querySelector('[data-audit-search]');
        const catBtns = auditWidget.querySelectorAll('[data-audit-cat]');
        const viewBtns = auditWidget.querySelectorAll('[data-audit-view]');
        const streamEl = auditWidget.querySelector('[data-audit-stream]');
        const tableWrap = auditWidget.querySelector('[data-audit-table-wrap]');
        const tbody = auditWidget.querySelector('[data-audit-tbody]');
        const totalBadge = auditWidget.querySelector('[data-audit-total-badge]');
        const pageInfo = auditWidget.querySelector('[data-audit-page-info]');
        const prevBtn = auditWidget.querySelector('[data-audit-prev]');
        const nextBtn = auditWidget.querySelector('[data-audit-next]');

        let state = {
            q: '',
            category: '',
            page: 1,
            totalPages: Number(auditWidget.dataset.auditPages || 1),
        };
        let debounceTimer = null;

        const escapeHtml = (str) => String(str ?? '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        const fetchAuditPage = async () => {
            const params = new URLSearchParams({
                q: state.q,
                category: state.category,
                page: String(state.page),
                per_page: '15',
            });
            try {
                const res = await fetch(`/calculations/audit-logs?${params.toString()}`, {
                    headers: { Accept: 'application/json' },
                });
                if (!res.ok) return;
                const data = await res.json();
                state.page = data.page;
                state.totalPages = data.total_pages;

                if (totalBadge) totalBadge.textContent = `${data.total} EVENTS`;
                if (pageInfo) pageInfo.textContent = `PAGE ${data.page} / ${data.total_pages}`;
                if (prevBtn) prevBtn.disabled = data.page <= 1;
                if (nextBtn) nextBtn.disabled = data.page >= data.total_pages;

                if (streamEl) {
                    if (!data.items.length) {
                        streamEl.innerHTML = '<div class="text-muted" style="padding: 1rem 0;">Tidak ada catatan audit yang cocok.</div>';
                    } else {
                        streamEl.innerHTML = data.items.map((log) => `
                            <div class="audit-node">
                                <span class="audit-dot" aria-hidden="true"></span>
                                <div class="audit-node-main">
                                    <span class="badge badge-neutral">${escapeHtml(log.action)}</span>
                                    <strong>${escapeHtml(log.actor_name || 'Sistem')}</strong>
                                    <span class="mono card-tag">${escapeHtml(log.entity_table)} #${escapeHtml(log.entity_id)}</span>
                                </div>
                                <div class="audit-node-meta">
                                    <span>${escapeHtml(log.ip_address)}</span>
                                    <span>&bull;</span>
                                    <span class="tabular-nums">${escapeHtml(log.created_at)}</span>
                                </div>
                            </div>
                        `).join('');
                    }
                }

                if (tbody) {
                    if (!data.items.length) {
                        tbody.innerHTML = '<tr><td colspan="5" class="text-muted" style="text-align: center; padding: 1.25rem;">Tidak ada catatan audit yang cocok.</td></tr>';
                    } else {
                        tbody.innerHTML = data.items.map((log) => `
                            <tr>
                                <td class="mono tabular-nums">${escapeHtml(log.created_at)}</td>
                                <td>${escapeHtml(log.actor_name || 'Sistem')}</td>
                                <td><span class="badge badge-neutral">${escapeHtml(log.action)}</span></td>
                                <td class="mono tabular-nums">${escapeHtml(log.entity_table)} #${escapeHtml(log.entity_id)}</td>
                                <td class="mono tabular-nums">${escapeHtml(log.ip_address)}</td>
                            </tr>
                        `).join('');
                    }
                }
            } catch {}
        };

        searchInput?.addEventListener('input', () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                state.q = searchInput.value.trim();
                state.page = 1;
                fetchAuditPage();
            }, 250);
        });

        for (const btn of catBtns) {
            btn.addEventListener('click', () => {
                for (const b of catBtns) b.classList.toggle('is-active', b === btn);
                state.category = btn.dataset.auditCat || '';
                state.page = 1;
                fetchAuditPage();
            });
        }

        for (const vBtn of viewBtns) {
            vBtn.addEventListener('click', () => {
                const mode = vBtn.dataset.auditView;
                for (const b of viewBtns) b.classList.toggle('is-active', b === vBtn);
                streamEl?.classList.toggle('is-hidden', mode === 'table');
                tableWrap?.classList.toggle('is-hidden', mode !== 'table');
            });
        }

        prevBtn?.addEventListener('click', () => {
            if (state.page > 1) {
                state.page -= 1;
                fetchAuditPage();
            }
        });

        nextBtn?.addEventListener('click', () => {
            if (state.page < state.totalPages) {
                state.page += 1;
                fetchAuditPage();
            }
        });
    }
}
