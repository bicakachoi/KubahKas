/**
 * smoothScroller.js — Frame-Rate Independent Momentum Scroller & Parallax
 * Continuous-time exponential deceleration: factor = 1 - exp(-10 * dt)
 * Equivalent to E(t) = min(1, 1.001 - 2^(-10t)) across 60Hz, 120Hz, and 144Hz
 */

class SmoothScroller {
    constructor() {
        this.locked = false;
        this.currentY = window.scrollY || 0;
        this.targetY = this.currentY;
        this.rafId = null;
        this.lastTime = 0;
        this.isAnimating = false;
        this.topoEl = null;
    }

    init() {
        this.topoEl = document.querySelector('.topo-backdrop svg');
        const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        const isTouch = window.matchMedia('(pointer: coarse)').matches;

        if (!reduceMotion && !isTouch) {
            window.addEventListener('wheel', (e) => this.onWheel(e), { passive: false });
        }

        window.addEventListener('scroll', () => {
            if (!this.isAnimating) {
                this.currentY = window.scrollY;
                this.targetY = this.currentY;
            }
            this.updateParallax();
        }, { passive: true });

        window.addEventListener('resize', () => {
            this.targetY = Math.min(this.targetY, this.maxScroll());
        }, { passive: true });

        this.updateParallax();
    }

    maxScroll() {
        return Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    }

    onWheel(event) {
        if (this.locked) {
            const insideScrollable = event.target?.closest?.('.cmd-list, .notif-list, [data-scroll-allow]');
            if (insideScrollable) {
                return;
            }
            event.preventDefault();
            return;
        }

        if (event.ctrlKey || event.metaKey) return;

        // Allow native scroll inside horizontal tables or scrollable inputs
        const scrollable = event.target?.closest?.('.table-wrap, textarea, select');
        if (scrollable && scrollable.scrollHeight > scrollable.clientHeight) {
            return;
        }

        event.preventDefault();

        if (!this.isAnimating) {
            this.currentY = window.scrollY;
            this.targetY = this.currentY;
        }

        const delta = event.deltaMode === 1
            ? event.deltaY * 36
            : event.deltaMode === 2
                ? event.deltaY * window.innerHeight
                : event.deltaY;

        this.targetY = Math.max(0, Math.min(this.maxScroll(), this.targetY + delta));

        if (!this.rafId) {
            this.isAnimating = true;
            this.lastTime = performance.now();
            this.rafId = requestAnimationFrame((now) => this.tick(now));
        }
    }

    tick(now) {
        if (this.locked) {
            this.stopAnimation();
            return;
        }

        const dt = Math.min(0.05, Math.max(0.001, (now - this.lastTime) / 1000));
        this.lastTime = now;

        // Smooth exponential damping (frame-rate independent for 60Hz/120Hz/144Hz)
        const factor = 1 - Math.exp(-10 * dt);
        this.currentY += (this.targetY - this.currentY) * factor;

        if (Math.abs(this.targetY - this.currentY) < 0.35) {
            this.currentY = this.targetY;
            window.scrollTo(0, this.currentY);
            this.updateParallax();
            this.stopAnimation();
            return;
        }

        window.scrollTo(0, this.currentY);
        this.updateParallax();
        this.rafId = requestAnimationFrame((ts) => this.tick(ts));
    }

    stopAnimation() {
        if (this.rafId) {
            cancelAnimationFrame(this.rafId);
            this.rafId = null;
        }
        this.isAnimating = false;
    }

    updateParallax() {
        if (!this.topoEl) return;
        const offset = -(window.scrollY * 0.04);
        this.topoEl.style.setProperty('--parallax-y', `${offset.toFixed(2)}px`);
    }

    lock() {
        this.locked = true;
        this.stopAnimation();
        document.documentElement.style.overflow = 'hidden';
        document.body.style.overflow = 'hidden';
    }

    unlock() {
        this.locked = false;
        document.documentElement.style.overflow = '';
        document.body.style.overflow = '';
        this.currentY = window.scrollY;
        this.targetY = this.currentY;
    }
}

export const smoothScroller = new SmoothScroller();
