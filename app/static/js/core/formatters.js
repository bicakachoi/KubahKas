export function parseDigits(raw) {
    const cleaned = String(raw || '').replace(/[^\d]/g, '');
    return cleaned === '' ? 0 : Number.parseInt(cleaned, 10);
}

export function formatIdr(amount) {
    const value = Number(amount) || 0;
    const prefix = value < 0 ? '-Rp ' : 'Rp ';
    return prefix + Math.abs(value).toLocaleString('id-ID');
}
