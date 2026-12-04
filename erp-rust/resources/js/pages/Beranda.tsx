import { Head, Link, usePage } from '@inertiajs/react';

import PageHeader from '@/components/PageHeader';
import AppLayout from '@/layouts/AppLayout';
import { inquiryCode, roleLabel, statusPill } from '@/lib/ui';
import type { InquirySummary, Role } from '@/types/inertia';

interface Desk {
    role: Role;
    name: string;
    count: number;
    mine: boolean;
}

const MACHINE: [string, string, string, string][] = [
    ['AI-01', 'Kebutuhan', 'online', 'bm-lamp'],
    ['AI-02', 'Matching', 'online', 'bm-lamp'],
    ['AI-03', 'Bundling', 'sintetis', 'bm-lamp bm-lamp-violet'],
    ['AI-04', 'Forecast', 'sintetis', 'bm-lamp bm-lamp-violet'],
    ['DB', 'PostgreSQL', 'tersambung', 'bm-lamp'],
];

export default function Beranda({ desks, queue }: { desks: Desk[]; queue: InquirySummary[] }) {
    const user = usePage().props.auth.user!;

    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title="Beranda" />
            <PageHeader
                eyebrow={user.role === 'admin' ? 'Semua meja' : `Meja ${roleLabel[user.role]}`}
                title="Beranda"
            />

            <section className="flex flex-col gap-3.5">
                <h2 className="bm-label">Antrian</h2>
                <ol className="grid grid-cols-[repeat(auto-fit,minmax(min(190px,100%),1fr))] gap-3">
                    {desks.map((desk, index) => (
                        <li key={desk.role} className="bm-desk" data-mine={desk.mine}>
                            <span className="font-mono text-xs text-muted">
                                0{index + 1} · {desk.name}
                            </span>
                            <span className="bm-display text-5xl leading-none font-bold tabular-nums">
                                {desk.count}
                            </span>
                            {desk.mine && <span className="bm-pill bm-pill-blue self-start">Meja Anda</span>}
                        </li>
                    ))}
                </ol>
            </section>

            <div className="flex flex-wrap items-start gap-5">
                <section className="bm-panel flex min-w-0 flex-[999_1_560px] flex-col gap-3 p-[22px]">
                    <div className="flex items-center justify-between gap-3">
                        <h2 className="bm-display text-[22px] font-semibold">
                            {user.role === 'admin' ? 'Terbaru' : 'Menunggu Anda'}
                        </h2>
                        <span className="font-mono text-xs text-dim">{queue.length} inquiry</span>
                    </div>
                    {queue.length > 0 ? (
                        <ul className="flex flex-col gap-1">
                            {queue.map((inquiry) => (
                                <li key={inquiry.id}>
                                    <Link href={`/transaksi/${inquiry.id}`} className="bm-row">
                                        <span className="flex-none font-mono text-[13px] text-azure-text">
                                            {inquiryCode(inquiry.id)}
                                        </span>
                                        <span className="min-w-0 flex-1 truncate text-sm">
                                            {inquiry.requirement ?? 'Disembunyikan'}
                                        </span>
                                        <span className={statusPill[inquiry.status].className}>
                                            {statusPill[inquiry.status].label}
                                        </span>
                                    </Link>
                                </li>
                            ))}
                        </ul>
                    ) : (
                        <p className="rounded-2xl border border-dashed border-line-strong p-[18px] text-sm text-muted">
                            Tidak ada antrian.
                        </p>
                    )}
                </section>

                <section className="bm-panel flex min-w-0 flex-[1_1_300px] flex-col gap-3 p-[22px]">
                    <h2 className="bm-display text-[22px] font-semibold">Status mesin</h2>
                    <ul className="flex flex-col">
                        {MACHINE.map(([id, name, state, lamp]) => (
                            <li
                                key={id}
                                className="flex items-center gap-3 border-b border-dashed border-line py-[11px]"
                            >
                                <span className={lamp} />
                                <span className="w-14 flex-none font-mono text-xs text-muted">{id}</span>
                                <span className="min-w-0 flex-1 text-sm">{name}</span>
                                <span className="font-mono text-xs text-muted">{state}</span>
                            </li>
                        ))}
                    </ul>
                </section>
            </div>
        </div>
    );
}

Beranda.layout = AppLayout;
