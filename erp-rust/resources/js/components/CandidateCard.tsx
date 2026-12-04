import type { ReactNode } from 'react';

export default function CandidateCard({
    rank,
    sku,
    name,
    score,
    children,
}: {
    rank: number;
    sku: string;
    name: string;
    score: number | null;
    children?: ReactNode;
}) {
    return (
        <li className="flex flex-col gap-3 rounded-2xl border border-line-strong bg-raised px-[18px] py-3.5">
            <div className="grid grid-cols-[32px_minmax(0,1fr)_auto] items-center gap-3">
                <span className="font-mono text-[13px] text-azure-text">#{rank}</span>
                <span className="flex min-w-0 flex-col gap-0.5">
                    <span className="truncate font-mono text-sm">{sku}</span>
                    <span className="truncate text-sm text-muted">{name}</span>
                </span>
                <span className="flex flex-col items-end">
                    <span className="bm-display text-2xl font-semibold tabular-nums">
                        {score === null ? '—' : score.toFixed(2)}
                    </span>
                    <span className="bm-label text-[10px] text-dim">skor BM25</span>
                </span>
            </div>
            {children}
        </li>
    );
}
