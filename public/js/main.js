import { initThemeEngine } from './core/themeEngine.js';
import { initI18nEngine } from './core/i18nEngine.js';
import { smoothScroller } from './core/smoothScroller.js?v=20261227';
import { initVectorMotifs } from './core/vectorMotifs.js';
import { initLedgerForm } from './modules/ledger-form.js?v=20261227';
import { initCalculatorLive } from './modules/calculator-live.js?v=20261224';
import { initReportExport } from './modules/report-export.js?v=20261213';
import { initCommandPalette } from './modules/commandPalette.js?v=20261227';
import { initLedgerSearch } from './modules/ledgerSearch.js?v=20261228';
import { initCashflowCharts } from './modules/cashflowChart.js?v=20261205';
import { initKioskMode } from './modules/kioskMode.js?v=20261205';
import { initQrTransparency } from './modules/qrTransparency.js?v=20261217';
import { initNotificationEngine } from './modules/notificationEngine.js?v=20261227';
import { initPublicBoard } from './modules/publicBoard.js?v=20261229';

function initConfirmations() {
    const confirmElements = document.querySelectorAll('[data-confirm]');
    for (const el of confirmElements) {
        const handler = (event) => {
            if (!window.confirm(el.dataset.confirm || 'Lanjutkan tindakan ini?')) {
                event.preventDefault();
            }
        };
        if (el.tagName === 'FORM') {
            el.addEventListener('submit', handler);
        } else {
            el.addEventListener('click', handler);
        }
    }
}

function initMobileDrawer() {
    const toggle = document.querySelector('[data-drawer-toggle]');
    const sidebar = document.querySelector('[data-sidebar]');
    const backdrop = document.querySelector('[data-sidebar-backdrop]');
    if (!toggle || !sidebar || !backdrop) return;

    const closeDrawer = () => {
        sidebar.classList.remove('is-open');
        backdrop.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
        smoothScroller.unlock();
    };

    const openDrawer = () => {
        sidebar.classList.add('is-open');
        backdrop.classList.add('is-open');
        toggle.setAttribute('aria-expanded', 'true');
        smoothScroller.lock();
    };

    toggle.addEventListener('click', () => {
        if (sidebar.classList.contains('is-open')) {
            closeDrawer();
        } else {
            openDrawer();
        }
    });

    backdrop.addEventListener('click', closeDrawer);
    window.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && sidebar.classList.contains('is-open')) {
            closeDrawer();
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initThemeEngine();
    initI18nEngine();
    initVectorMotifs();
    smoothScroller.init();
    initMobileDrawer();
    initConfirmations();
    initCommandPalette();
    initLedgerSearch();
    initLedgerForm();
    initCalculatorLive();
    initReportExport();
    initCashflowCharts();
    initKioskMode();
    initQrTransparency();
    initNotificationEngine();
    initPublicBoard();
});
