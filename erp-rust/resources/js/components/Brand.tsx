import { useId } from 'react';

export default function Brand({ size = 32 }: { size?: number }) {
    const gradient = `brand${useId().replace(/[^a-zA-Z0-9_-]/g, '')}`;

    return (
        <span className="inline-flex min-h-11 items-center gap-3">
            <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
                <defs>
                    <linearGradient id={gradient} x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse">
                        <stop offset="0" stopColor="#E05BFF" />
                        <stop offset="1" stopColor="#2F8BFF" />
                    </linearGradient>
                </defs>
                <circle cx="16" cy="16" r="13.5" fill="none" stroke={`url(#${gradient})`} strokeWidth="2.5" />
                <circle cx="16" cy="16" r="7.5" fill="none" stroke={`url(#${gradient})`} strokeWidth="2.5" />
                <circle cx="16" cy="16" r="2.4" fill="#F5F6FF" />
            </svg>
            <span className="bm-display flex flex-col text-base leading-[0.98] font-bold tracking-[0.08em]">
                <span>LILIANG</span>
                <span>ERP</span>
            </span>
        </span>
    );
}
