export function initReportExport() {
    const printBtn = document.getElementById('printReportBtn');
    if (printBtn) {
        printBtn.addEventListener('click', () => {
            window.print();
        });
    }

    const form = document.getElementById('reportFilterForm');
    const fromInput = document.getElementById('r_from');
    const toInput = document.getElementById('r_to');
    if (!form || !fromInput || !toInput) return;

    const months = ['JAN', 'FEB', 'MAR', 'APR', 'MEI', 'JUN', 'JUL', 'AGU', 'SEP', 'OKT', 'NOV', 'DES'];
    const fmtDate = (iso) => {
        if (!iso) return '-';
        const [y, m, d] = iso.split('-').map(Number);
        return `${String(d).padStart(2, '0')} ${months[(m || 1) - 1]} ${y}`;
    };

    const syncReadout = () => {
        const fromOut = document.querySelector('[data-horizon-readout="from"]');
        const toOut = document.querySelector('[data-horizon-readout="to"]');
        const spanOut = document.querySelector('[data-horizon-span]');
        if (fromOut) fromOut.textContent = fmtDate(fromInput.value);
        if (toOut) toOut.textContent = fmtDate(toInput.value);
        if (spanOut && fromInput.value && toInput.value) {
            const d1 = new Date(fromInput.value);
            const d2 = new Date(toInput.value);
            const days = Math.max(1, Math.round((d2 - d1) / 86400000) + 1);
            spanOut.textContent = `${days} HARI`;
        }
    };

    for (const btn of document.querySelectorAll('[data-horizon-trigger]')) {
        btn.addEventListener('click', () => {
            const target = btn.dataset.horizonTrigger === 'from' ? fromInput : toInput;
            if (typeof target.showPicker === 'function') {
                target.showPicker();
            } else {
                target.focus();
                target.click();
            }
        });
    }

    fromInput.addEventListener('change', () => {
        syncReadout();
        form.submit();
    });

    toInput.addEventListener('change', () => {
        syncReadout();
        form.submit();
    });

    for (const pBtn of document.querySelectorAll('[data-horizon-preset]')) {
        pBtn.addEventListener('click', () => {
            const mode = pBtn.dataset.horizonPreset;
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
                const start = new Date(today.getFullYear(), today.getMonth(), 1);
                fromInput.value = toIso(start);
                toInput.value = toIso(today);
            } else if (mode === 'prev7d') {
                const end = new Date(today);
                end.setDate(today.getDate() - 7);
                const start = new Date(end);
                start.setDate(end.getDate() - 6);
                fromInput.value = toIso(start);
                toInput.value = toIso(end);
            }
            syncReadout();
            form.submit();
        });
    }

    syncReadout();
}
