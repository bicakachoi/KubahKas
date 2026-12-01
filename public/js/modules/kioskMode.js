/**
 * kioskMode.js — Fullscreen Mosque TV / Kiosk Transparency Mode
 * Auto-refreshes every 60 seconds while kiosk mode is active
 */

const KIOSK_KEY = 'kubahkas_kiosk';

export function initKioskMode() {
    const toggleBtn = document.querySelector('[data-kiosk-toggle]');
    if (!toggleBtn) return;

    let refreshTimer = null;

    const enableKiosk = async (enterFullscreen) => {
        document.body.classList.add('kiosk-active');
        try {
            sessionStorage.setItem(KIOSK_KEY, '1');
        } catch {}
        if (enterFullscreen && document.documentElement.requestFullscreen && !document.fullscreenElement) {
            try {
                await document.documentElement.requestFullscreen();
            } catch {}
        }
        clearInterval(refreshTimer);
        refreshTimer = setInterval(() => window.location.reload(), 60000);
    };

    const disableKiosk = async () => {
        document.body.classList.remove('kiosk-active');
        try {
            sessionStorage.removeItem(KIOSK_KEY);
        } catch {}
        clearInterval(refreshTimer);
        if (document.fullscreenElement && document.exitFullscreen) {
            try {
                await document.exitFullscreen();
            } catch {}
        }
    };

    toggleBtn.addEventListener('click', () => {
        if (document.body.classList.contains('kiosk-active')) {
            disableKiosk();
        } else {
            enableKiosk(true);
        }
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && document.body.classList.contains('kiosk-active')) {
            disableKiosk();
        }
    });

    try {
        if (sessionStorage.getItem(KIOSK_KEY) === '1') {
            enableKiosk(false);
        }
    } catch {}
}
