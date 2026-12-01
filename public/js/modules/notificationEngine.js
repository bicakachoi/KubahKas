/**
 * notificationEngine.js — In-App Notification Center & Native Device Alerts
 * Uses Web Notifications API + Service Worker (Zero third-party bloatware)
 */

import { smoothScroller } from '../core/smoothScroller.js?v=20261227';

const LAST_ID_KEY = 'kubahkas_last_notif_id';

function escapeHtml(str) {
    return String(str ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
}

export function initNotificationEngine() {
    const trigger = document.querySelector('[data-notif-trigger]');
    const drawer = document.querySelector('[data-notif-drawer]');
    const backdrop = document.querySelector('[data-notif-backdrop]');
    if (!trigger || !drawer || !backdrop) return;

    const countEl = document.querySelector('[data-notif-count]');
    const listEl = drawer.querySelector('[data-notif-list]');
    const permBtn = drawer.querySelector('[data-notif-permission]');
    const testBtn = drawer.querySelector('[data-notif-test]');
    const readAllBtn = drawer.querySelector('[data-notif-read-all]');
    const closeBtn = drawer.querySelector('[data-notif-close]');
    const csrfToken = drawer.dataset.csrf || '';

    let swReg = null;
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js').then((reg) => {
            swReg = reg;
        }).catch(() => {});
    }

    const syncPermissionBtn = () => {
        if (!permBtn || !('Notification' in window)) {
            if (permBtn) permBtn.textContent = 'DEVICE ALERTS UNSUPPORTED';
            return;
        }
        const perm = Notification.permission;
        if (perm === 'granted') {
            permBtn.textContent = 'DEVICE ALERTS: ACTIVE';
            permBtn.disabled = true;
        } else if (perm === 'denied') {
            permBtn.textContent = 'DEVICE ALERTS: BLOCKED';
        } else {
            permBtn.textContent = 'ENABLE DEVICE ALERTS';
        }
    };

    const showDeviceNotification = async (item) => {
        if (!('Notification' in window) || Notification.permission !== 'granted') return;
        const options = {
            body: item.body,
            tag: `kubahkas-${item.id}`,
            data: { url: item.target_url || '/' },
        };
        try {
            if (swReg && typeof swReg.showNotification === 'function') {
                await swReg.showNotification(item.title, options);
                return;
            }
            const n = new Notification(item.title, options);
            n.onclick = () => {
                window.focus();
                window.location.href = item.target_url || '/';
            };
        } catch {}
    };

    const renderList = (feed) => {
        if (countEl) {
            countEl.textContent = String(feed.unread_count || 0);
            countEl.classList.toggle('is-nonzero', (feed.unread_count || 0) > 0);
        }
        if (!listEl) return;
        if (!feed.items?.length) {
            listEl.innerHTML = '<div class="cmd-empty mono">NO NOTIFICATIONS</div>';
            return;
        }
        listEl.innerHTML = feed.items.map((item) => `
            <a href="${escapeHtml(item.target_url || '/')}" class="notif-item ${Number(item.is_read) === 0 ? 'is-unread' : ''}" data-notif-id="${item.id}">
                <div class="notif-item-head">
                    <span class="badge ${item.severity === 'critical' ? 'badge-rejected' : item.severity === 'warning' ? 'badge-pending' : 'badge-approved'}">${escapeHtml(item.event_code)}</span>
                    <span class="mono card-tag">${escapeHtml(item.created_at)}</span>
                </div>
                <div class="notif-item-title">${escapeHtml(item.title)}</div>
                <div class="notif-item-body">${escapeHtml(item.body)}</div>
            </a>
        `).join('');
    };

    const fetchFeed = async (triggerDevice = true) => {
        try {
            const res = await fetch('/notifications?limit=25', { headers: { Accept: 'application/json' } });
            if (!res.ok) return;
            const feed = await res.json();
            renderList(feed);

            const lastSeen = Number(localStorage.getItem(LAST_ID_KEY) || 0);
            if (triggerDevice && lastSeen > 0 && feed.latest_id > lastSeen) {
                const fresh = feed.items.filter((x) => Number(x.id) > lastSeen && Number(x.is_read) === 0);
                for (const item of fresh.slice(0, 3)) {
                    await showDeviceNotification(item);
                }
            }
            if (feed.latest_id > lastSeen) {
                localStorage.setItem(LAST_ID_KEY, String(feed.latest_id));
            }
        } catch {}
    };

    const postAction = async (url, bodyObj) => {
        const body = new URLSearchParams({ _csrf: csrfToken, ...bodyObj });
        const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: body.toString(),
        });
        if (res.ok) {
            const feed = await res.json();
            renderList(feed);
            return feed;
        }
        return null;
    };

    const openDrawer = () => {
        drawer.classList.add('is-open');
        backdrop.classList.add('is-open');
        smoothScroller.lock();
        fetchFeed(false);
    };

    const closeDrawer = () => {
        drawer.classList.remove('is-open');
        backdrop.classList.remove('is-open');
        smoothScroller.unlock();
    };

    trigger.addEventListener('click', openDrawer);
    closeBtn?.addEventListener('click', closeDrawer);
    backdrop.addEventListener('click', closeDrawer);

    permBtn?.addEventListener('click', async () => {
        if (!('Notification' in window)) return;
        await Notification.requestPermission();
        syncPermissionBtn();
    });

    readAllBtn?.addEventListener('click', () => postAction('/notifications/read', { notif_id: '0' }));

    testBtn?.addEventListener('click', async () => {
        const feed = await postAction('/notifications/test', {});
        if (feed?.items?.length) {
            await showDeviceNotification(feed.items[0]);
        }
    });

    listEl?.addEventListener('click', (e) => {
        const link = e.target.closest('[data-notif-id]');
        if (link) {
            postAction('/notifications/read', { notif_id: link.dataset.notifId });
        }
    });

    syncPermissionBtn();
    fetchFeed(false);
    setInterval(() => {
        if (document.visibilityState === 'visible') fetchFeed(true);
    }, 25000);
}
