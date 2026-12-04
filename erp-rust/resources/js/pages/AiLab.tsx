import { Head } from '@inertiajs/react';
import { useState } from 'react';

import Attributes from '@/components/Attributes';
import CandidateCard from '@/components/CandidateCard';
import PageHeader from '@/components/PageHeader';
import AppLayout from '@/layouts/AppLayout';
import { usePreview } from '@/lib/usePreview';

const MODULES = [
    {
        id: 'AI-01',
        title: 'Kebutuhan',
        status: 'Online',
        tone: 'bm-pill-blue',
        method: 'Rule-based, Indonesia–Inggris.',
        data: 'teks inquiry',
    },
    {
        id: 'AI-02',
        title: 'Matching',
        status: 'Online',
        tone: 'bm-pill-blue',
        method: 'BM25 dengan gerbang rasa.',
        data: 'katalog supplier',
    },
    {
        id: 'AI-03',
        title: 'Bundling',
        status: 'Sintetis',
        tone: 'bm-pill-violet',
        method: 'Association rules.',
        data: '16 keranjang sintetis',
    },
    {
        id: 'AI-04',
        title: 'Forecast',
        status: 'Sintetis',
        tone: 'bm-pill-violet',
        method: 'Moving average 4 minggu.',
        data: '24 minggu sintetis',
    },
];

export default function AiLab({ method }: { method: string }) {
    const [text, setText] = useState('Butuh lemon powder untuk minuman');
    const preview = usePreview(text);

    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title="AI Lab" />
            <PageHeader title="AI Lab" aside={<span className="bm-pill bm-pill-warn">Belum divalidasi</span>} />

            <div className="grid grid-cols-[repeat(auto-fit,minmax(min(260px,100%),1fr))] gap-4">
                {MODULES.map((module) => (
                    <article key={module.id} className="bm-panel flex flex-col gap-3 p-6">
                        <div className="flex items-center justify-between gap-3">
                            <span className="font-mono text-[13px] text-muted">{module.id}</span>
                            <span className={`bm-pill ${module.tone}`}>{module.status}</span>
                        </div>
                        <h2 className="bm-display text-[26px] font-semibold">{module.title}</h2>
                        <p className="text-sm text-muted">{module.method}</p>
                        <p className="text-[13.5px]">
                            <span className="text-dim">Data: </span>
                            {module.data}
                        </p>
                    </article>
                ))}
            </div>

            <section className="bm-panel flex flex-col gap-5 p-6">
                <div className="flex flex-wrap items-center justify-between gap-3">
                    <h2 className="bm-display text-[22px] font-semibold">Uji mesin</h2>
                    <span className="font-mono text-xs text-dim">{method} · 5 SKU demo</span>
                </div>
                <label htmlFor="lab-text" className="sr-only">
                    Teks uji
                </label>
                <input
                    id="lab-text"
                    value={text}
                    onChange={(event) => setText(event.target.value)}
                    className="bm-input"
                />
                <div className="flex flex-wrap gap-6">
                    <div className="min-w-0 flex-[1_1_260px]">
                        <Attributes requirement={preview?.requirement} />
                    </div>
                    <ol className="flex min-w-0 flex-[999_1_380px] flex-col gap-2.5">
                        {preview?.candidates.map((candidate) => (
                            <CandidateCard key={candidate.sku} {...candidate}>
                                <div className="flex flex-wrap gap-1.5">
                                    {candidate.explanation.matched_terms.map((term) => (
                                        <span key={term} className="bm-flag">
                                            {term}
                                        </span>
                                    ))}
                                </div>
                            </CandidateCard>
                        ))}
                        {preview && preview.candidates.length === 0 && (
                            <p className="rounded-2xl border border-dashed border-line-strong p-4 text-sm">
                                0 kandidat
                            </p>
                        )}
                    </ol>
                </div>
            </section>
        </div>
    );
}

AiLab.layout = AppLayout;
