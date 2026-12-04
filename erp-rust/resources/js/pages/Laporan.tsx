import { Head } from '@inertiajs/react';

import PageHeader from '@/components/PageHeader';
import AppLayout from '@/layouts/AppLayout';

interface Report {
    id: string;
    title: string;
    group: 'AI' | 'Operasional';
}

export default function Laporan({ reports }: { reports: Report[] }) {
    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title="Laporan" />
            <PageHeader eyebrow={`${reports.length} laporan`} title="Laporan" />

            <div className="grid grid-cols-[repeat(auto-fit,minmax(min(280px,100%),1fr))] gap-3">
                {reports.map((report) => (
                    <article key={report.id} className="bm-panel flex flex-col gap-3 p-[22px]">
                        <span
                            className={report.group === 'AI' ? 'bm-pill bm-pill-blue self-start' : 'bm-pill self-start'}
                        >
                            {report.group}
                        </span>
                        <h2 className="text-base font-semibold">{report.title}</h2>
                        <span className="bm-pill bm-pill-dim mt-auto self-start">Segera</span>
                    </article>
                ))}
            </div>
        </div>
    );
}

Laporan.layout = AppLayout;
