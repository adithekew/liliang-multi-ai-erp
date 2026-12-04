import { Head, Link } from '@inertiajs/react';

import PageHeader from '@/components/PageHeader';
import AppLayout from '@/layouts/AppLayout';
import { inquiryCode, roleLabel, statusPill } from '@/lib/ui';
import type { InquirySummary } from '@/types/inertia';

export default function Index({ inquiries, can_create }: { inquiries: InquirySummary[]; can_create: boolean }) {
    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title="Transaksi" />
            <PageHeader
                title="Transaksi"
                aside={
                    can_create && (
                        <Link href="/transaksi/baru" className="bm-btn">
                            Inquiry baru
                        </Link>
                    )
                }
            />

            <section className="bm-panel p-2">
                {inquiries.length > 0 ? (
                    <ul className="flex flex-col gap-1">
                        {inquiries.map((inquiry) => (
                            <li key={inquiry.id}>
                                <Link href={`/transaksi/${inquiry.id}`} className="bm-row flex-wrap sm:flex-nowrap">
                                    <span className="w-24 flex-none font-mono text-[13px] text-azure-text">
                                        {inquiryCode(inquiry.id)}
                                    </span>
                                    <span className="min-w-0 flex-1 truncate text-sm">
                                        {inquiry.requirement ?? 'Disembunyikan'}
                                    </span>
                                    <span className="font-mono text-xs text-dim">{roleLabel[inquiry.next_role]}</span>
                                    <span className={statusPill[inquiry.status].className}>
                                        {statusPill[inquiry.status].label}
                                    </span>
                                </Link>
                            </li>
                        ))}
                    </ul>
                ) : (
                    <p className="p-5 text-sm text-muted">Belum ada inquiry.</p>
                )}
            </section>
        </div>
    );
}

Index.layout = AppLayout;
