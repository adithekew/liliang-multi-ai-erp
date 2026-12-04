import { Head, Link } from '@inertiajs/react';

import Topo from '@/components/Topo';

interface Props {
    error: {
        status: number;
        message: string;
    };
}

export default function Error({ error }: Props) {
    return (
        <div className="relative flex min-h-dvh flex-col items-center justify-center gap-6 overflow-hidden px-4 text-center">
            <Head title={String(error.status)} />
            <Topo corner={false} className="opacity-40" />
            <span className="bm-display relative text-[clamp(80px,14vw,160px)] leading-none font-bold tracking-[-0.04em]">
                {error.status}
            </span>
            <p className="relative text-muted">{error.message}</p>
            <Link href="/" className="bm-ghost relative">
                Kembali
            </Link>
        </div>
    );
}
