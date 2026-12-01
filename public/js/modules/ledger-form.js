import { formatIdr, parseDigits } from '../core/formatters.js';

export function initLedgerForm() {
    const form = document.getElementById('ledgerForm');
    if (!form) return;

    const typeSelect = form.querySelector('#tx_type');
    const dateInput = form.querySelector('#tx_date');
    const categoryGroup = form.querySelector('[data-role="category-group"]');
    const categorySelect = form.querySelector('#category_id');
    const fundSelect = form.querySelector('#fund_id');
    const accountSelect = form.querySelector('#account_id');
    const targetAccountGroup = form.querySelector('[data-role="target-account-group"]');
    const targetAccountSelect = form.querySelector('#target_account_id');
    const sourceLabel = form.querySelector('[data-role="source-account-label"]');
    const amountInput = form.querySelector('[data-currency-input]');
    const amountPreview = form.querySelector('[data-role="currency-preview"]');
    const descInput = form.querySelector('#description');
    const thresholdBadge = form.querySelector('[data-role="threshold-guard"]');
    const thresholdBar = form.querySelector('[data-role="threshold-meter"]');
    const threshold = Number(form.dataset.threshold || 2000000);
    const userRole = form.dataset.userRole || '';

    // Slide wizard elements
    const slides = Array.from(form.querySelectorAll('[data-wizard-slide]'));
    const stepBtns = Array.from(form.querySelectorAll('[data-wizard-step]'));
    const prevBtn = form.querySelector('[data-wizard-prev]');
    const nextBtn = form.querySelector('[data-wizard-next]');
    const submitBtn = form.querySelector('[data-wizard-submit]');
    const modeCards = Array.from(form.querySelectorAll('[data-mode-card]'));
    const nodeFlowEl = form.querySelector('[data-node-flow]');
    let currentSlide = 0;
    let maxUnlockedSlide = 0;

    const syncModeCards = () => {
        const mode = typeSelect.value;
        for (const card of modeCards) {
            const active = card.dataset.modeCard === mode;
            card.classList.toggle('is-selected', active);
            card.setAttribute('aria-pressed', String(active));
        }
    };

    const syncNodeFlow = () => {
        if (!nodeFlowEl) return;
        const mode = typeSelect.value;
        const catText = categorySelect.selectedOptions[0]?.value ? categorySelect.selectedOptions[0].textContent.trim() : 'KATEGORI';
        const fundText = fundSelect.selectedOptions[0]?.textContent.split('(')[0].trim() || 'DANA';
        const accText = accountSelect.selectedOptions[0]?.textContent.split('(')[0].trim() || 'AKUN';
        const targetText = targetAccountSelect.selectedOptions[0]?.value ? targetAccountSelect.selectedOptions[0].textContent.trim() : 'TUJUAN';

        if (mode === 'transfer') {
            nodeFlowEl.innerHTML = `
                <span class="node-pill">${accText}</span>
                <span class="node-connector"></span>
                <span class="node-pill">${fundText}</span>
                <span class="node-connector"></span>
                <span class="node-pill">${targetText}</span>
            `;
        } else {
            nodeFlowEl.innerHTML = `
                <span class="node-pill">${catText}</span>
                <span class="node-connector"></span>
                <span class="node-pill">${fundText}</span>
                <span class="node-connector"></span>
                <span class="node-pill">${accText}</span>
            `;
        }
    };

    const syncTicketSummary = () => {
        const setTxt = (role, val) => {
            const el = form.querySelector(`[data-ticket="${role}"]`);
            if (el) el.textContent = val;
        };
        const typeLabel = typeSelect.selectedOptions[0]?.textContent.split('(')[0].trim() || typeSelect.value;
        const fundLabel = fundSelect.selectedOptions[0]?.textContent.split('(')[0].trim() || '-';
        const accLabel = accountSelect.selectedOptions[0]?.textContent.split('(')[0].trim() || '-';
        const digits = parseDigits(amountInput?.value || '');
        setTxt('type', typeLabel);
        setTxt('date', dateInput?.value || '-');
        setTxt('fund', fundLabel);
        setTxt('account', accLabel);
        setTxt('amount', formatIdr(digits));
        setTxt('status', thresholdBadge?.textContent || 'AUTO-POSTED');

        const banner = form.querySelector('[data-anomaly-banner]');
        const bannerText = form.querySelector('[data-anomaly-text]');
        if (banner && bannerText) {
            banner.classList.add('is-hidden');
            const params = new URLSearchParams({
                tx_type: typeSelect.value,
                fund_id: fundSelect.value || '1',
                tx_date: dateInput?.value || '',
                amount_idr: String(digits),
            });
            fetch(`/transactions/check-anomaly?${params.toString()}`, { headers: { Accept: 'application/json' } })
                .then((r) => (r.ok ? r.json() : null))
                .then((res) => {
                    if (!res) return;
                    const msgs = [];
                    if (res.duplicate_warning) {
                        msgs.push(`Terdeteksi nominal & tanggal identik dengan ${res.duplicate_ref}.`);
                    }
                    if (res.split_warning) {
                        msgs.push(`Akumulasi pengeluaran harian (${formatIdr(res.daily_total)}) melampaui batas approval.`);
                    }
                    if (msgs.length) {
                        bannerText.textContent = msgs.join(' ');
                        banner.classList.remove('is-hidden');
                    }
                })
                .catch(() => {});
        }
    };

    const syncTypeMode = () => {
        const mode = typeSelect.value;
        const isTransfer = mode === 'transfer';

        categoryGroup.classList.toggle('is-hidden', isTransfer);
        targetAccountGroup.classList.toggle('is-hidden', !isTransfer);
        categorySelect.required = !isTransfer;
        targetAccountSelect.required = isTransfer;
        sourceLabel.textContent = isTransfer ? 'Akun Sumber (Asal Dana)' : 'Akun Kas / Rekening';

        for (const option of categorySelect.options) {
            if (!option.value) continue;
            const matches = option.dataset.txType === mode;
            option.hidden = !matches;
            option.disabled = !matches;
        }

        const selectedOpt = categorySelect.selectedOptions[0];
        if (selectedOpt && selectedOpt.disabled) {
            categorySelect.value = '';
        }
        syncModeCards();
        syncThresholdGuard();
        syncNodeFlow();
    };

    const syncDefaultFund = () => {
        const selected = categorySelect.selectedOptions[0];
        if (!selected) return;
        const defaultFund = selected.dataset.defaultFund;
        if (defaultFund && defaultFund !== '0') {
            fundSelect.value = defaultFund;
        }
        syncNodeFlow();
    };

    const syncThresholdGuard = () => {
        if (!thresholdBadge || !amountInput) return;
        const digits = parseDigits(amountInput.value);
        const isExpense = typeSelect.value === 'expense';
        if (thresholdBar) {
            const pct = isExpense ? Math.min(100, Math.round((digits / Math.max(1, threshold)) * 100)) : 0;
            thresholdBar.style.width = `${pct}%`;
        }
        if (!isExpense || digits === 0) {
            thresholdBadge.textContent = 'AUTO-POSTED';
            thresholdBadge.className = 'badge badge-approved';
            return;
        }
        if (userRole === 'secretary' && digits > threshold) {
            thresholdBadge.textContent = 'REQUIRES CHAIRMAN APPROVAL';
            thresholdBadge.className = 'badge badge-pending';
        } else {
            thresholdBadge.textContent = 'AUTO-POSTED';
            thresholdBadge.className = 'badge badge-approved';
        }
    };

    const syncAmountPreview = () => {
        if (!amountInput || !amountPreview) return;
        const digits = parseDigits(amountInput.value);
        amountPreview.textContent = formatIdr(digits);
        syncThresholdGuard();
    };

    const validateSlide = (idx) => {
        if (idx === 0) {
            if (!typeSelect.value || !dateInput?.value) {
                return false;
            }
        }
        if (idx === 1) {
            if (typeSelect.value !== 'transfer' && !categorySelect.value) {
                categorySelect.focus();
                return false;
            }
            if (!fundSelect.value || !accountSelect.value) {
                return false;
            }
            if (typeSelect.value === 'transfer' && (!targetAccountSelect.value || targetAccountSelect.value === accountSelect.value)) {
                targetAccountSelect.focus();
                return false;
            }
        }
        if (idx === 2) {
            const digits = parseDigits(amountInput?.value || '');
            if (digits <= 0) {
                amountInput?.focus();
                return false;
            }
        }
        return true;
    };

    const goToSlide = (idx) => {
        if (idx < 0 || idx >= slides.length || idx > maxUnlockedSlide) return;
        currentSlide = idx;
        slides.forEach((s, i) => s.classList.toggle('is-active', i === currentSlide));
        stepBtns.forEach((b, i) => {
            const locked = i > maxUnlockedSlide;
            b.classList.toggle('is-active', i === currentSlide);
            b.classList.toggle('is-done', i < currentSlide);
            b.classList.toggle('is-locked', locked);
            b.disabled = locked;
            b.setAttribute('aria-disabled', String(locked));
        });
        if (prevBtn) prevBtn.classList.toggle('is-hidden', currentSlide === 0);
        if (nextBtn) nextBtn.classList.toggle('is-hidden', currentSlide === slides.length - 1);
        if (submitBtn) submitBtn.classList.toggle('is-hidden', currentSlide !== slides.length - 1);
        if (currentSlide === slides.length - 1) syncTicketSummary();
    };

    for (const card of modeCards) {
        card.addEventListener('click', () => {
            typeSelect.value = card.dataset.modeCard;
            syncTypeMode();
        });
    }

    for (const btn of stepBtns) {
        btn.addEventListener('click', () => {
            const target = Number(btn.dataset.wizardStep);
            if (target <= maxUnlockedSlide) {
                goToSlide(target);
            }
        });
    }

    prevBtn?.addEventListener('click', () => goToSlide(currentSlide - 1));
    nextBtn?.addEventListener('click', () => {
        if (validateSlide(currentSlide)) {
            maxUnlockedSlide = Math.max(maxUnlockedSlide, currentSlide + 1);
            goToSlide(currentSlide + 1);
        }
    });

    // Abstract Interactive Timeline Date Picker
    const timelineStrip = form.querySelector('[data-timeline-strip]');
    const timelineReadout = form.querySelector('[data-timeline-readout]');
    const customDateBtn = form.querySelector('[data-timeline-custom]');

    const renderTimeline = () => {
        if (!dateInput || !timelineStrip) return;
        const selectedIso = dateInput.value;
        const today = new Date();
        const dayNames = ['MIN', 'SEN', 'SEL', 'RAB', 'KAM', 'JUM', 'SAB'];
        const monthNames = ['JAN', 'FEB', 'MAR', 'APR', 'MEI', 'JUN', 'JUL', 'AGU', 'SEP', 'OKT', 'NOV', 'DES'];

        if (timelineReadout && selectedIso) {
            const [y, m, d] = selectedIso.split('-').map(Number);
            const dt = new Date(y, (m || 1) - 1, d || 1);
            timelineReadout.textContent = `${dayNames[dt.getDay()]} // ${String(d).padStart(2, '0')} ${monthNames[dt.getMonth()]} ${y}`;
        }

        const nodes = [];
        for (let offset = -4; offset <= 0; offset++) {
            const dt = new Date(today);
            dt.setDate(today.getDate() + offset);
            const iso = dt.toISOString().slice(0, 10);
            const labelDay = offset === 0 ? 'HARI INI' : offset === -1 ? 'KEMARIN' : dayNames[dt.getDay()];
            const labelDate = `${String(dt.getDate()).padStart(2, '0')} ${monthNames[dt.getMonth()]}`;
            nodes.push(`
                <button type="button" class="timeline-node ${iso === selectedIso ? 'is-active' : ''}" data-timeline-iso="${iso}">
                    <span class="timeline-node-day">${labelDay}</span>
                    <span class="timeline-node-date tabular-nums">${labelDate}</span>
                </button>
            `);
        }
        timelineStrip.innerHTML = nodes.join('');
    };

    timelineStrip?.addEventListener('click', (e) => {
        const btn = e.target.closest('[data-timeline-iso]');
        if (!btn || !dateInput) return;
        dateInput.value = btn.dataset.timelineIso;
        renderTimeline();
    });

    customDateBtn?.addEventListener('click', () => {
        if (!dateInput) return;
        if (typeof dateInput.showPicker === 'function') {
            dateInput.showPicker();
        } else {
            dateInput.focus();
            dateInput.click();
        }
    });

    dateInput?.addEventListener('change', renderTimeline);
    renderTimeline();

    // Quick Amount Chips
    for (const aBtn of form.querySelectorAll('[data-add-amount]')) {
        aBtn.addEventListener('click', () => {
            if (!amountInput) return;
            const current = parseDigits(amountInput.value);
            const add = Number(aBtn.dataset.addAmount || 0);
            amountInput.value = String(current + add);
            syncAmountPreview();
        });
    }

    // 1-Click Smart Presets
    const presetButtons = form.querySelectorAll('[data-preset]');
    for (const btn of presetButtons) {
        btn.addEventListener('click', () => {
            const presetType = btn.dataset.presetType || 'income';
            const presetDesc = btn.dataset.presetDesc || '';
            const keyword = (btn.dataset.presetKeyword || '').toLowerCase();

            typeSelect.value = presetType;
            syncTypeMode();

            if (keyword) {
                for (const opt of categorySelect.options) {
                    if (!opt.disabled && opt.value && opt.textContent.toLowerCase().includes(keyword)) {
                        categorySelect.value = opt.value;
                        syncDefaultFund();
                        break;
                    }
                }
            }

            if (descInput && presetDesc) {
                descInput.value = presetDesc;
            }

            for (const b of presetButtons) b.classList.remove('is-active');
            btn.classList.add('is-active');
            syncNodeFlow();
        });
    }

    // Interactive Receipt Dropzone
    const dropzone = form.querySelector('[data-dropzone]');
    const fileInput = form.querySelector('#receipt');
    const fileLabel = form.querySelector('[data-dropzone-label]');
    const filePreview = form.querySelector('[data-dropzone-preview]');

    if (dropzone && fileInput) {
        const handleFile = (file) => {
            if (!file) return;
            if (fileLabel) fileLabel.textContent = `${file.name} (${Math.round(file.size / 1024)} KB)`;
            if (filePreview) {
                if (file.type.startsWith('image/')) {
                    filePreview.src = URL.createObjectURL(file);
                    filePreview.classList.remove('is-hidden');
                } else {
                    filePreview.classList.add('is-hidden');
                }
            }
        };
        fileInput.addEventListener('change', () => handleFile(fileInput.files?.[0]));
        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.classList.add('is-dragover');
        });
        dropzone.addEventListener('dragleave', () => dropzone.classList.remove('is-dragover'));
        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('is-dragover');
            if (e.dataTransfer?.files?.length) {
                fileInput.files = e.dataTransfer.files;
                handleFile(e.dataTransfer.files[0]);
            }
        });
    }

    typeSelect.addEventListener('change', syncTypeMode);
    categorySelect.addEventListener('change', syncDefaultFund);
    fundSelect.addEventListener('change', syncNodeFlow);
    accountSelect.addEventListener('change', syncNodeFlow);
    targetAccountSelect.addEventListener('change', syncNodeFlow);
    if (amountInput) {
        amountInput.addEventListener('input', syncAmountPreview);
        syncAmountPreview();
    }

    syncTypeMode();
    goToSlide(0);
}
