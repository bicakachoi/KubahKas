/**
 * qrTransparency.js — Pure Vanilla JS Inline SVG QR Code (Byte Mode, ECC-L) & Copy Link
 * Zero external dependencies
 */

const EXP = new Uint8Array(512);
const LOG = new Uint8Array(256);
(() => {
    let x = 1;
    for (let i = 0; i < 255; i++) {
        EXP[i] = x;
        LOG[x] = i;
        x = (x << 1) ^ (x & 0x80 ? 0x11d : 0);
    }
    for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
})();

function gfMul(a, b) {
    return a === 0 || b === 0 ? 0 : EXP[LOG[a] + LOG[b]];
}

function rsEncode(data, ecCount) {
    let gen = [1];
    for (let i = 0; i < ecCount; i++) {
        const next = new Array(gen.length + 1).fill(0);
        for (let j = 0; j < gen.length; j++) {
            next[j] ^= gen[j];
            next[j + 1] ^= gfMul(gen[j], EXP[i]);
        }
        gen = next;
    }
    const rem = new Array(data.length + ecCount).fill(0);
    for (let i = 0; i < data.length; i++) rem[i] = data[i];
    for (let i = 0; i < data.length; i++) {
        const coef = rem[i];
        if (coef !== 0) {
            for (let j = 0; j < gen.length; j++) {
                rem[i + j] ^= gfMul(gen[j], coef);
            }
        }
    }
    return rem.slice(data.length);
}

// Version specs for ECC-L (Byte mode): [ver, size, dataCodewords, ecCodewords, alignPos]
const SPECS = [
    [1, 21, 19, 7, []],
    [2, 25, 34, 10, [18]],
    [3, 29, 55, 15, [22]],
    [4, 33, 80, 20, [26]],
    [5, 37, 108, 26, [30]],
    [6, 41, 136, 36, [34]],
];

function buildQrMatrix(text) {
    const bytes = Array.from(new TextEncoder().encode(text));
    const spec = SPECS.find((s) => bytes.length + 2 <= s[2]) || SPECS[SPECS.length - 1];
    const [ver, size, dataCw, ecCw, align] = spec;
    const clipped = bytes.slice(0, dataCw - 2);

    const bits = [];
    const pushBits = (val, len) => {
        for (let i = len - 1; i >= 0; i--) bits.push((val >> i) & 1);
    };

    pushBits(0b0100, 4); // Byte mode
    pushBits(clipped.length, 8);
    for (const b of clipped) pushBits(b, 8);
    pushBits(0, Math.min(4, dataCw * 8 - bits.length));
    while (bits.length % 8 !== 0) bits.push(0);

    const codewords = [];
    for (let i = 0; i < bits.length; i += 8) {
        let val = 0;
        for (let j = 0; j < 8; j++) val = (val << 1) | bits[i + j];
        codewords.push(val);
    }
    const pads = [0xec, 0x11];
    let p = 0;
    while (codewords.length < dataCw) {
        codewords.push(pads[p % 2]);
        p++;
    }

    const allBytes = codewords.concat(rsEncode(codewords, ecCw));
    const allBits = [];
    for (const b of allBytes) {
        for (let i = 7; i >= 0; i--) allBits.push((b >> i) & 1);
    }

    const m = Array.from({ length: size }, () => new Array(size).fill(null));
    const locked = Array.from({ length: size }, () => new Array(size).fill(false));

    const setMod = (r, c, v, lock = true) => {
        if (r >= 0 && r < size && c >= 0 && c < size) {
            m[r][c] = v ? 1 : 0;
            if (lock) locked[r][c] = true;
        }
    };

    const drawFinder = (r0, c0) => {
        for (let r = -1; r <= 7; r++) {
            for (let c = -1; c <= 7; c++) {
                const inOuter = r >= 0 && r <= 6 && c >= 0 && c <= 6;
                const onEdge = r === 0 || r === 6 || c === 0 || c === 6;
                const inCore = r >= 2 && r <= 4 && c >= 2 && c <= 4;
                setMod(r0 + r, c0 + c, inOuter && (onEdge || inCore));
            }
        }
    };

    drawFinder(0, 0);
    drawFinder(0, size - 7);
    drawFinder(size - 7, 0);

    for (const pos of align) {
        for (let r = -2; r <= 2; r++) {
            for (let c = -2; c <= 2; c++) {
                const dark = Math.max(Math.abs(r), Math.abs(c)) === 2 || (r === 0 && c === 0);
                setMod(pos + r, pos + c, dark);
            }
        }
    }

    for (let i = 8; i < size - 8; i++) {
        setMod(6, i, i % 2 === 0);
        setMod(i, 6, i % 2 === 0);
    }
    setMod(size - 8, 8, 1);

    // Reserve format info (ECC-L + Mask 0 => 0x77C4)
    const fmt = 0x77c4;
    for (let i = 0; i < 15; i++) {
        const bit = (fmt >> (14 - i)) & 1;
        if (i < 6) setMod(8, i, bit);
        else if (i === 6) setMod(8, 7, bit);
        else if (i === 7) setMod(8, 8, bit);
        else if (i === 8) setMod(7, 8, bit);
        else setMod(14 - i, 8, bit);

        if (i < 8) setMod(size - 1 - i, 8, bit);
        else setMod(8, size - 15 + i, bit);
    }

    // Place data bits with mask 0 ((r + c) % 2 === 0)
    let bitIdx = 0;
    let up = true;
    for (let col = size - 1; col > 0; col -= 2) {
        if (col === 6) col--;
        for (let i = 0; i < size; i++) {
            const r = up ? size - 1 - i : i;
            for (let dx = 0; dx < 2; dx++) {
                const c = col - dx;
                if (!locked[r][c]) {
                    const raw = bitIdx < allBits.length ? allBits[bitIdx++] : 0;
                    m[r][c] = raw ^ ((r + c) % 2 === 0 ? 1 : 0);
                }
            }
        }
        up = !up;
    }
    return { size, matrix: m };
}

function renderQrSvg(url) {
    const { size, matrix } = buildQrMatrix(url);
    const rects = [];
    for (let r = 0; r < size; r++) {
        for (let c = 0; c < size; c++) {
            if (matrix[r][c] === 1) {
                rects.push(`<rect x="${c}" y="${r}" width="1" height="1" />`);
            }
        }
    }
    return `<svg viewBox="0 0 ${size} ${size}" fill="#1A1C19" shape-rendering="crispEdges" role="img" aria-label="QR Code Transparansi">${rects.join('')}</svg>`;
}

export function initQrTransparency() {
    const boxes = document.querySelectorAll('[data-qr-box]');
    if (!boxes.length) return;

    for (const box of boxes) {
        const path = box.getAttribute('data-qr-target') || '/transparansi';
        const targetUrl = path.startsWith('http') ? path : `${window.location.origin}${path}`;
        const svgMarkup = renderQrSvg(targetUrl);

        const slot = box.querySelector('[data-qr-svg]');
        if (slot) slot.innerHTML = svgMarkup;
        const urlEl = box.querySelector('[data-qr-url]');
        if (urlEl) urlEl.textContent = targetUrl;

        const copyBtn = box.querySelector('[data-copy-qr]');
        if (copyBtn) {
            copyBtn.addEventListener('click', async () => {
                try {
                    await navigator.clipboard.writeText(targetUrl);
                    const prev = copyBtn.textContent;
                    copyBtn.textContent = 'COPIED';
                    setTimeout(() => { copyBtn.textContent = prev; }, 1600);
                } catch {}
            });
        }
    }
}
