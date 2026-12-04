import { Head, Link } from '@inertiajs/react';

import Attributes from '@/components/Attributes';
import CandidateCard from '@/components/CandidateCard';
import AppLayout from '@/layouts/AppLayout';
import { DESKS, inquiryCode, roleLabel, statusPill } from '@/lib/ui';
import type { Candidate, InquirySummary, Requirement } from '@/types/inertia';

interface Run {
    id: number;
    method: string;
    latency_ms: number;
    candidate_count: number;
}

interface Props {
    inquiry: InquirySummary;
    requirement: Requirement | null;
    run: Run | null;
    candidates: Candidate[];
    can_match: boolean;
}

export default function Show({ inquiry, requirement, run, candidates, can_match }: Props) {
    const current = DESKS.findIndex((desk) => desk.key === inquiry.next_role);
    const pill = statusPill[inquiry.status];

    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title={inquiryCode(inquiry.id)} />
            <div className="flex flex-wrap items-center gap-3">
                <Link href="/transaksi" className="bm-icon-btn" aria-label="Kembali ke daftar">
                    <svg className="bm-ico" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
                        <path d="M15 18l-6-6 6-6" />
                    </svg>
                </Link>
                <h1 className="bm-display text-[40px] leading-none font-bold tracking-[-0.03em]">
                    {inquiryCode(inquiry.id)}
                </h1>
                <span className={pill.className}>{pill.label}</span>
                <span className="ml-auto font-mono text-xs text-dim">{inquiry.customer_ref}</span>
            </div>

            <ol className="grid grid-cols-[repeat(auto-fit,minmax(min(120px,100%),1fr))] gap-2.5">
                {DESKS.map((desk, index) => (
                    <li
                        key={desk.key}
                        className="bm-step"
                        data-state={index < current ? 'done' : index === current ? 'now' : 'todo'}
                    >
                        <span className="font-mono text-xs">0{index + 1}</span>
                        <span className="bm-step-name text-sm font-semibold">{desk.name}</span>
                    </li>
                ))}
            </ol>

            {inquiry.requirement !== null && (
                <section className="bm-panel flex flex-col gap-6 p-7">
                    <div className="flex flex-col gap-2.5">
                        <h2 className="bm-label">Kebutuhan</h2>
                        <blockquote className="rounded-2xl border border-line bg-ground px-5 py-4 text-[17px] leading-normal">
                            {inquiry.requirement}
                        </blockquote>
                    </div>

                    <div className="flex flex-wrap gap-6">
                        <div className="flex min-w-0 flex-[1_1_260px] flex-col gap-2.5">
                            <h2 className="bm-label">AI-01</h2>
                            <Attributes requirement={requirement} />
                        </div>
                        <div className="flex min-w-0 flex-[999_1_380px] flex-col gap-2.5">
                            <div className="flex items-center justify-between gap-3">
                                <h2 className="bm-label">AI-02</h2>
                                {run && (
                                    <span className="font-mono text-xs text-dim">
                                        {run.method} · {run.latency_ms} ms
                                    </span>
                                )}
                            </div>
                            {candidates.length > 0 ? (
                                <ol className="flex flex-col gap-2.5">
                                    {candidates.map((candidate) => (
                                        <CandidateCard key={candidate.rank} {...candidate}>
                                            <div className="flex flex-wrap gap-1.5">
                                                <span className="bm-flag">bentuk {candidate.product_form}</span>
                                                <span className="bm-flag bm-flag-warn">Menunggu Technical</span>
                                                <span className="bm-flag">Halal belum dicek</span>
                                            </div>
                                        </CandidateCard>
                                    ))}
                                </ol>
                            ) : (
                                <p className="rounded-2xl border border-dashed border-line-strong p-4 text-sm">
                                    {run ? 'Tidak ada kandidat.' : 'Belum dicari.'}
                                </p>
                            )}
                        </div>
                    </div>
                </section>
            )}

            <div className="flex flex-wrap items-center justify-between gap-4 rounded-[18px] border border-line-strong bg-ground px-[22px] py-[18px]">
                <span className="bm-label text-azure-text">Berikutnya · {roleLabel[inquiry.next_role]}</span>
                {can_match ? (
                    <Link href={`/transaksi/${inquiry.id}/match`} method="post" as="button" className="bm-btn">
                        Jalankan matching
                    </Link>
                ) : (
                    <span className="bm-pill">Menunggu {roleLabel[inquiry.next_role]}</span>
                )}
            </div>
        </div>
    );
}

Show.layout = AppLayout;
