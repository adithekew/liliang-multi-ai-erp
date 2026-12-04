import { useId } from 'react';

function ring(cx: number, cy: number, rx: number, ry: number, t: number, seed: number): string {
    const steps = 140;
    let d = '';
    for (let i = 0; i <= steps; i++) {
        const a = (i / steps) * Math.PI * 2;
        const wobble =
            1 +
            0.07 * Math.sin(3 * a + seed + t * 1.7) +
            0.045 * Math.sin(5 * a - 1.3 + seed * 0.7 + t * 2.4) +
            0.025 * Math.sin(8 * a + t * 3.1);
        const x = cx + rx * wobble * Math.cos(a);
        const y = cy + ry * wobble * Math.sin(a);
        d += `${i === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)} `;
    }
    return `${d}Z `;
}

// Four bands of rings around the centred search engine, plus a smaller field in the corner.
const FIELD = (() => {
    const bands = ['', '', '', ''];
    for (let k = 0; k < 16; k++) {
        const t = k / 15;
        bands[Math.min(3, Math.floor(k / 4))] += ring(720, 470, 560 + t * 760, 310 + t * 470, t, 0.6);
    }
    let corner = '';
    for (let k = 0; k < 9; k++) {
        const t = k / 8;
        corner += ring(1270, 860, 40 + t * 380, 26 + t * 250, t, 2.1);
    }
    return { bands, corner };
})();

export default function Topo({ corner = true, className = '' }: { corner?: boolean; className?: string }) {
    const id = `topo${useId().replace(/[^a-zA-Z0-9_-]/g, '')}`;

    return (
        <svg
            viewBox="0 0 1440 900"
            preserveAspectRatio="xMidYMid slice"
            aria-hidden="true"
            className={`pointer-events-none absolute inset-0 h-full w-full ${className}`}
        >
            <defs>
                <radialGradient id={`${id}a`} cx="720" cy="470" r="1000" gradientUnits="userSpaceOnUse">
                    <stop offset="0" stopColor="#E05BFF" />
                    <stop offset="0.45" stopColor="#7C5CFF" />
                    <stop offset="1" stopColor="#2F8BFF" />
                </radialGradient>
                <radialGradient id={`${id}b`} cx="1270" cy="860" r="430" gradientUnits="userSpaceOnUse">
                    <stop offset="0" stopColor="#E05BFF" />
                    <stop offset="1" stopColor="#2F8BFF" />
                </radialGradient>
            </defs>
            <g className="bm-field">
                {FIELD.bands.map((d, index) => (
                    <path
                        key={index}
                        d={d}
                        stroke={`url(#${id}a)`}
                        className={`bm-ring ${['', 'bm-ring-b', 'bm-ring-c', 'bm-ring-d'][index]}`}
                    />
                ))}
            </g>
            {corner && <path d={FIELD.corner} stroke={`url(#${id}b)`} className="bm-ring bm-ring-e" />}
        </svg>
    );
}
