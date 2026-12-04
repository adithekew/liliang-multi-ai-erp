import { Head, Link, router, usePage } from '@inertiajs/react';
import { type FormEvent, useState } from 'react';

import Attributes from '@/components/Attributes';
import Brand from '@/components/Brand';
import CandidateCard from '@/components/CandidateCard';
import Topo from '@/components/Topo';
import { usePreview } from '@/lib/usePreview';

const SUGGESTIONS: [string, string][] = [
    ['stroberi · susu', 'Butuh strawberry flavor untuk minuman susu dairy'],
    ['mangga · minuman', 'Butuh mango flavor untuk beverage'],
    ['vanila · roti', 'Butuh vanilla flavor untuk bakery'],
    ['lemon bubuk', 'Butuh lemon powder untuk minuman; verifikasi bentuk'],
    ['raspberry', 'Butuh raspberry flavor untuk minuman'],
];

const STEPS = [
    ['Sales', 'Inquiry & sampel'],
    ['Technical', 'Label 0–3'],
    ['Manager Operasional', 'Persetujuan'],
    ['Gudang', 'Stok & Surat Jalan'],
    ['Selesai', 'Terkirim'],
];

const MODULES = [
    {
        id: 'AI-01',
        title: 'Kebutuhan',
        status: 'Online',
        tone: 'bm-pill-blue',
        method: 'Rule-based, Indonesia–Inggris.',
        out: '"Rasa Susu Strowbery" → strawberry · dairy',
    },
    {
        id: 'AI-02',
        title: 'Matching',
        status: 'Online',
        tone: 'bm-pill-blue',
        method: 'BM25 dengan gerbang rasa.',
        out: '"raspberry" → 0 kandidat',
    },
    {
        id: 'AI-03',
        title: 'Bundling',
        status: 'Sintetis',
        tone: 'bm-pill-violet',
        method: 'Association rules.',
        out: 'FLV-LEMON-05 → FLV-MANG-03 · lift 3.2',
    },
    {
        id: 'AI-04',
        title: 'Forecast',
        status: 'Sintetis',
        tone: 'bm-pill-violet',
        method: 'Moving average 4 minggu.',
        out: 'MAE 6.53 · WMAPE 11.65%',
    },
];

const PACKS = [
    ['Powder', '300 g', 'per unit'],
    ['Paste', '200 ml', 'per botol'],
    ['Liquid', '500 ml', 'per dirigen'],
    ['Jenis lain', 'Pending', 'belum ditetapkan'],
];

const ROLES = [
    ['Sales', 'Inquiry & sampel'],
    ['Technical', 'Review kandidat'],
    ['Manager Operasional', 'Persetujuan'],
    ['Gudang', 'Stok & Surat Jalan'],
    ['Admin', 'User & audit'],
];

function SectionTitle({ children }: { children: string }) {
    return (
        <h2 className="bm-display text-center text-[clamp(34px,4.6vw,60px)] leading-none font-bold tracking-[-0.03em]">
            {children}
        </h2>
    );
}

export default function Landing() {
    const { auth } = usePage().props;
    const [query, setQuery] = useState(SUGGESTIONS[0][1]);
    const preview = usePreview(query);

    function explore(event: FormEvent) {
        event.preventDefault();
        router.visit(`/transaksi/baru?q=${encodeURIComponent(query.trim())}`);
    }

    return (
        <div className="bm-fadein">
            <Head title="Jelajahi rasa" />

            <header className="sticky top-0 z-20 border-b border-white/5 bg-[rgba(5,5,11,0.78)] backdrop-blur-[14px]">
                <div className="mx-auto grid max-w-[1280px] grid-cols-[1fr_auto] items-center gap-4 px-4 py-3.5 md:grid-cols-[1fr_auto_1fr]">
                    <Brand />
                    <nav aria-label="Bagian halaman" className="hidden gap-1.5 justify-self-center md:flex">
                        <a className="bm-navlink" href="#alur">
                            Cara kerja
                        </a>
                        <a className="bm-navlink" href="#modul">
                            Modul AI
                        </a>
                        <a className="bm-navlink" href="#stok">
                            Stok
                        </a>
                        <a className="bm-navlink" href="#peran">
                            Peran
                        </a>
                    </nav>
                    <Link href={auth.user ? '/beranda' : '/login'} className="bm-pill-btn justify-self-end">
                        {auth.user ? 'Beranda' : 'Masuk'}
                    </Link>
                </div>
            </header>

            <section className="relative flex min-h-[860px] items-center overflow-hidden">
                <Topo />
                <div
                    aria-hidden="true"
                    className="absolute inset-0 bg-[radial-gradient(ellipse_44%_42%_at_50%_52%,rgba(5,5,11,0.94)_0%,rgba(5,5,11,0.7)_50%,rgba(5,5,11,0)_100%)]"
                />
                <div
                    aria-hidden="true"
                    className="absolute inset-x-0 bottom-0 h-40 bg-[linear-gradient(180deg,rgba(5,5,11,0),#05050B)]"
                />

                <div className="bm-stagger relative mx-auto flex w-full max-w-[1000px] flex-col items-center gap-[26px] px-4 pt-22 pb-32 text-center">
                    <h1 className="bm-display text-[clamp(54px,8.4vw,124px)] leading-[0.92] font-bold tracking-[-0.035em] text-balance">
                        Jelajahi rasa.
                    </h1>
                    <form onSubmit={explore} className="flex w-full max-w-[740px] flex-col items-center gap-[18px]">
                        <label htmlFor="omnibox" className="sr-only">
                            Kebutuhan pelanggan
                        </label>
                        <div className="bm-omnibox flex h-[68px] w-full items-center gap-3 rounded-full border-[1.5px] border-[rgba(245,246,255,0.85)] bg-[rgba(5,5,11,0.75)] pr-2 pl-7">
                            <span className="hidden font-mono text-sm whitespace-nowrap text-dim sm:inline">
                                liliang://cari?q=
                            </span>
                            <input
                                id="omnibox"
                                value={query}
                                onChange={(event) => setQuery(event.target.value)}
                                placeholder="butuh rasa mangga untuk minuman"
                                className="h-full min-w-0 flex-1 border-0 bg-transparent text-lg outline-none placeholder:text-dim"
                            />
                            <button
                                type="submit"
                                aria-label="Jelajahi"
                                className="inline-flex size-[52px] flex-none items-center justify-center rounded-full hover:bg-white/10"
                            >
                                <svg
                                    className="bm-ico"
                                    width="26"
                                    height="26"
                                    viewBox="0 0 24 24"
                                    aria-hidden="true"
                                    strokeWidth="2.2"
                                >
                                    <circle cx="10.5" cy="10.5" r="6.5" />
                                    <path d="M20 20l-4.6-4.6" />
                                </svg>
                            </button>
                        </div>
                        <div className="flex flex-wrap items-center justify-center gap-2">
                            <span className="bm-label mr-1">Coba</span>
                            {SUGGESTIONS.map(([label, text]) => (
                                <button
                                    key={label}
                                    type="button"
                                    className="bm-chip"
                                    aria-pressed={query === text}
                                    onClick={() => setQuery(text)}
                                >
                                    {label}
                                </button>
                            ))}
                        </div>
                        <div className="flex flex-wrap justify-center gap-3.5 pt-2">
                            <button type="submit" className="bm-cta">
                                Jelajahi
                            </button>
                            <a className="bm-cta-ghost" href="#alur">
                                Cara kerja
                            </a>
                        </div>
                    </form>
                </div>

                <a
                    href="#mesin"
                    aria-label="Gulir ke pratinjau mesin"
                    className="absolute bottom-6 left-1/2 inline-flex h-[52px] w-11 -translate-x-1/2 items-center justify-center"
                >
                    <svg width="22" height="34" viewBox="0 0 22 34" aria-hidden="true">
                        <rect
                            x="1.5"
                            y="1.5"
                            width="19"
                            height="31"
                            rx="9.5"
                            fill="none"
                            stroke="#2F8BFF"
                            strokeWidth="1.5"
                        />
                        <line
                            className="bm-wheel"
                            x1="11"
                            y1="8"
                            x2="11"
                            y2="13"
                            stroke="#2F8BFF"
                            strokeWidth="2"
                            strokeLinecap="round"
                        />
                    </svg>
                </a>
            </section>

            <section id="mesin">
                <div className="mx-auto max-w-[1040px] px-4 pt-2 pb-26">
                    <div className="relative overflow-hidden rounded-[22px] border border-line bg-[#0a0a16] shadow-[0_40px_120px_rgba(76,60,255,0.2)]">
                        <div
                            aria-hidden="true"
                            className="bm-scan absolute inset-x-0 top-0 z-10 h-40 bg-[linear-gradient(180deg,rgba(124,92,255,0),rgba(124,92,255,0.08),rgba(124,92,255,0))]"
                        />
                        <div className="grid grid-cols-[1fr_minmax(0,2.4fr)_1fr] items-center gap-3.5 border-b border-[#1c1c36] px-[18px] py-3">
                            <span aria-hidden="true" className="flex gap-[7px]">
                                <span className="bm-dot" />
                                <span className="bm-dot" />
                                <span className="bm-dot" />
                            </span>
                            <span className="max-w-full justify-self-center truncate rounded-full border border-line bg-ground px-4 py-2 font-mono text-[12.5px] text-muted">
                                liliang://cari?q={query.trim().replace(/\s+/g, '+') || '…'}
                            </span>
                        </div>
                        <div className="grid grid-cols-[repeat(auto-fit,minmax(min(380px,100%),1fr))]">
                            <div className="flex flex-col gap-3.5 border-[#1c1c36] px-[26px] py-6 md:border-r">
                                <span className="bm-label text-ink">AI-01 · Kebutuhan</span>
                                <Attributes requirement={preview?.requirement} />
                            </div>
                            <div className="flex flex-col gap-3.5 px-[26px] py-6">
                                <span className="bm-label text-ink">AI-02 · Kandidat</span>
                                {preview && preview.candidates.length > 0 ? (
                                    <ol className="flex flex-col gap-2">
                                        {preview.candidates.map((candidate) => (
                                            <CandidateCard key={candidate.sku} {...candidate} />
                                        ))}
                                    </ol>
                                ) : (
                                    <div className="flex flex-col gap-2 rounded-2xl border border-dashed border-line-strong p-[18px]">
                                        <span className="bm-label text-warn">0 kandidat</span>
                                        <p className="text-[15px]">
                                            {preview?.requirement.flavor
                                                ? `Tidak ada SKU ${preview.requirement.flavor}.`
                                                : 'Rasa belum terbaca.'}
                                        </p>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            <section id="alur" className="border-t border-[#14142a]">
                <div className="mx-auto flex max-w-[1200px] flex-col gap-14 px-4 py-26">
                    <SectionTitle>Cara kerja</SectionTitle>
                    <div className="relative">
                        <span
                            aria-hidden="true"
                            className="absolute inset-x-[10%] top-[22px] hidden h-px bg-[linear-gradient(90deg,#E05BFF,#7C5CFF,#2F8BFF)] md:block"
                        />
                        <ol className="relative grid grid-cols-[repeat(auto-fit,minmax(min(190px,100%),1fr))] gap-x-5 gap-y-7">
                            {STEPS.map(([name, sub], index) => (
                                <li key={name} className="flex flex-col items-center gap-3 text-center">
                                    <span className="flex size-11 items-center justify-center rounded-full border border-[#4a4a78] bg-ground font-mono text-[13px] text-azure-text">
                                        0{index + 1}
                                    </span>
                                    <span className="bm-display text-[21px] font-semibold">{name}</span>
                                    <span className="text-sm text-muted">{sub}</span>
                                </li>
                            ))}
                        </ol>
                    </div>
                </div>
            </section>

            <section id="modul" className="border-t border-[#14142a] bg-[#08080f]">
                <div className="mx-auto flex max-w-[1200px] flex-col gap-12 px-4 py-26">
                    <SectionTitle>Modul AI</SectionTitle>
                    <div className="grid grid-cols-[repeat(auto-fit,minmax(min(260px,100%),1fr))] gap-4">
                        {MODULES.map((module) => (
                            <article key={module.id} className="bm-panel flex flex-col gap-3.5 p-[26px]">
                                <div className="flex items-center justify-between gap-3">
                                    <span className="font-mono text-[13px] text-muted">{module.id}</span>
                                    <span className={`bm-pill ${module.tone}`}>{module.status}</span>
                                </div>
                                <h3 className="bm-display text-2xl font-semibold">{module.title}</h3>
                                <p className="flex-1 text-sm text-muted">{module.method}</p>
                                <p className="border-t border-dashed border-line pt-3.5 font-mono text-[12.5px] leading-normal">
                                    {module.out}
                                </p>
                            </article>
                        ))}
                    </div>
                </div>
            </section>

            <section id="stok" className="border-t border-[#14142a]">
                <div className="mx-auto flex max-w-[1200px] flex-col items-center gap-11 px-4 py-26">
                    <SectionTitle>Stok per kemasan</SectionTitle>
                    <div className="flex flex-col items-center gap-1.5 text-center">
                        <span className="bm-display text-[clamp(64px,9vw,112px)] leading-none font-bold tracking-[-0.04em] tabular-nums">
                            1.452
                        </span>
                        <span className="text-[15px] text-muted">SKU stok fisik</span>
                    </div>
                    <div className="grid w-full grid-cols-[repeat(auto-fit,minmax(min(220px,100%),1fr))] gap-3.5">
                        {PACKS.map(([type, size, unit]) => (
                            <div
                                key={type}
                                className="bm-panel flex flex-col items-center gap-2 px-[22px] py-[26px] text-center"
                            >
                                <span className="bm-label">{type}</span>
                                <span className="bm-display text-[38px] font-semibold tracking-[-0.02em]">{size}</span>
                                <span className="text-sm text-muted">{unit}</span>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            <section id="peran" className="border-t border-[#14142a]">
                <div className="mx-auto flex max-w-[1200px] flex-col gap-11 px-4 pt-26 pb-28">
                    <SectionTitle>Masuk sebagai</SectionTitle>
                    <div className="grid grid-cols-[repeat(auto-fit,minmax(min(210px,100%),1fr))] gap-3.5">
                        {ROLES.map(([role, sub]) => (
                            <Link key={role} href="/login" className="bm-rolecard">
                                <span className="bm-display text-[22px] font-semibold">{role}</span>
                                <span className="text-sm text-muted">{sub}</span>
                                <span className="bm-display mt-auto text-xs font-semibold tracking-[0.14em] text-azure-text uppercase">
                                    Masuk →
                                </span>
                            </Link>
                        ))}
                    </div>
                </div>
            </section>

            <footer className="border-t border-[#14142a]">
                <div className="mx-auto flex max-w-[1200px] flex-wrap items-center justify-between gap-x-6 gap-y-3 px-4 py-7 font-mono text-xs text-dim">
                    <span>PT Liliang ERP</span>
                    <span>Pilot riset</span>
                </div>
            </footer>
        </div>
    );
}
