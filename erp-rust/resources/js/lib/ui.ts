import type { InquiryStatus, Role } from '@/types/inertia';

export const roleLabel: Record<Role, string> = {
    admin: 'Admin',
    sales: 'Sales',
    technical: 'Technical',
    manager: 'Manager Operasional',
    gudang: 'Gudang',
};

export const statusPill: Record<InquiryStatus, { label: string; className: string }> = {
    new: { label: 'Baru', className: 'bm-pill' },
    matched: { label: 'Ada kandidat', className: 'bm-pill bm-pill-blue' },
    no_match: { label: 'Tanpa kandidat', className: 'bm-pill bm-pill-dim' },
    tech_reviewed: { label: 'Direview Technical', className: 'bm-pill bm-pill-violet' },
    approved: { label: 'Disetujui', className: 'bm-pill bm-pill-ok' },
    returned: { label: 'Dikembalikan', className: 'bm-pill bm-pill-warn' },
};

export interface NavItem {
    href: string;
    label: string;
    only?: Role[];
    deny?: Role[];
}

export const NAV: NavItem[] = [
    { href: '/beranda', label: 'Beranda' },
    { href: '/transaksi', label: 'Transaksi' },
    { href: '/katalog', label: 'Katalog & Stok' },
    { href: '/ai-lab', label: 'AI Lab', deny: ['gudang'] },
    { href: '/laporan', label: 'Laporan' },
    { href: '/admin/users', label: 'Admin', only: ['admin'] },
];

export function navFor(role: Role): NavItem[] {
    return NAV.filter((item) => (!item.only || item.only.includes(role)) && !item.deny?.includes(role));
}

/** The order of the five desks an inquiry moves through. */
export const DESKS: { key: Role | 'done'; name: string }[] = [
    { key: 'sales', name: 'Sales' },
    { key: 'technical', name: 'Technical' },
    { key: 'manager', name: 'Manager Operasional' },
    { key: 'gudang', name: 'Gudang' },
    { key: 'done', name: 'Selesai' },
];

export function inquiryCode(id: number): string {
    return `INQ-${String(id).padStart(4, '0')}`;
}

export function cx(...classes: (string | false | null | undefined)[]): string {
    return classes.filter(Boolean).join(' ');
}
