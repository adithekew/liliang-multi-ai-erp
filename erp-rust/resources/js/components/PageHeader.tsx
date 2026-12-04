import type { ReactNode } from 'react';

export default function PageHeader({ eyebrow, title, aside }: { eyebrow?: string; title: string; aside?: ReactNode }) {
    return (
        <div className="flex flex-wrap items-end justify-between gap-4">
            <div className="flex flex-col gap-2.5">
                {eyebrow && <p className="bm-eyebrow">{eyebrow}</p>}
                <h1 className="bm-display text-[46px] leading-none font-bold tracking-[-0.03em]">{title}</h1>
            </div>
            {aside}
        </div>
    );
}
