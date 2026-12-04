import { useEffect } from 'react';

import Topo from '@/components/Topo';

const LINES: [string, string, string][] = [
    ['sesi', 'ok', 'text-azure-text'],
    ['AI-01 pembaca kebutuhan', 'siap', 'text-azure-text'],
    ['AI-02 BM25 katalog', 'siap', 'text-azure-text'],
    ['AI-03 · AI-04', 'data sintetis', 'text-violet-text'],
    ['PostgreSQL', 'tersambung', 'text-azure-text'],
];

export default function BootOverlay({ who, onDone }: { who: string; onDone: () => void }) {
    useEffect(() => {
        const timer = window.setTimeout(onDone, 1600);
        return () => window.clearTimeout(timer);
    }, [onDone]);

    return (
        <div role="status" className="fixed inset-0 z-50 flex items-center justify-center bg-ground px-4">
            <Topo corner={false} className="opacity-55" />
            <div className="bm-boot relative w-full max-w-[560px] overflow-hidden rounded-[22px] border border-line-strong bg-[#0a0a16] shadow-[0_40px_120px_rgba(76,60,255,0.3)]">
                <div className="flex items-center gap-3 border-b border-[#1c1c36] px-[18px] py-3">
                    <span aria-hidden="true" className="flex gap-[7px]">
                        <span className="bm-dot" />
                        <span className="bm-dot" />
                        <span className="bm-dot" />
                    </span>
                    <span className="truncate font-mono text-[13px] text-muted">liliang://erp · {who}</span>
                </div>
                <ol className="bm-bootlines flex flex-col gap-3 px-[26px] py-[22px] font-mono text-sm">
                    {LINES.map(([label, value, tone]) => (
                        <li key={label} className="flex justify-between gap-4">
                            <span>› {label}</span>
                            <span className={tone}>{value}</span>
                        </li>
                    ))}
                </ol>
                <div className="h-[3px] bg-raised">
                    <div className="bm-bootbar h-[3px] bg-[linear-gradient(90deg,#E05BFF,#7C5CFF,#2F8BFF)]" />
                </div>
            </div>
        </div>
    );
}
