import { Link, router, usePage } from '@inertiajs/react';
import { type ReactNode, useCallback, useEffect, useRef, useState } from 'react';

import BootOverlay from '@/components/BootOverlay';
import Brand from '@/components/Brand';
import { cx, NAV, navFor, roleLabel } from '@/lib/ui';

function navIndex(url: string): number {
    const index = NAV.findIndex((item) => url === item.href || url.startsWith(`${item.href}/`));
    return index === -1 ? 0 : index;
}

export default function AppLayout({ children }: { children: ReactNode }) {
    const page = usePage();
    const user = page.props.auth.user;
    const path = page.url.split('?')[0];

    const [leaving, setLeaving] = useState(false);
    const [loads, setLoads] = useState(0);
    const [booting, setBooting] = useState(Boolean(page.flash.boot));
    const direction = useRef<'left' | 'right'>('right');
    const previous = useRef(path);

    useEffect(() => {
        const offStart = router.on('start', (event) => {
            const next = event.detail.visit.url.pathname;
            direction.current = navIndex(next) < navIndex(previous.current) ? 'left' : 'right';
            if (event.detail.visit.method === 'get' && next !== previous.current) {
                setLeaving(true);
            }
            setLoads((count) => count + 1);
        });
        const offFinish = router.on('finish', () => setLeaving(false));
        return () => {
            offStart();
            offFinish();
        };
    }, []);

    useEffect(() => {
        previous.current = path;
    }, [path]);

    const finishBoot = useCallback(() => setBooting(false), []);

    if (!user) {
        return <>{children}</>;
    }

    return (
        <div className="bm-fadein flex min-h-dvh flex-col">
            {booting && <BootOverlay who={roleLabel[user.role]} onDone={finishBoot} />}

            <header className="sticky top-0 z-30 border-b border-[#14142a] bg-[rgba(5,5,11,0.88)] backdrop-blur-[14px]">
                <div className="mx-auto grid max-w-[1320px] grid-cols-[1fr_auto] items-center gap-x-4 gap-y-3 px-4 pt-3 md:grid-cols-[1fr_auto_1fr]">
                    <Link href="/beranda" aria-label="Liliang ERP, ke Beranda" className="justify-self-start">
                        <Brand size={30} />
                    </Link>
                    <nav
                        aria-label="Menu utama"
                        className="bm-tabs order-3 col-span-2 flex max-w-full gap-1 justify-self-stretch overflow-x-auto rounded-full border border-line bg-surface p-1 md:order-none md:col-span-1 md:justify-self-center"
                    >
                        {navFor(user.role).map((item) => {
                            const active = path === item.href || path.startsWith(`${item.href}/`);
                            return (
                                <Link
                                    key={item.href}
                                    href={item.href}
                                    className="bm-tab"
                                    aria-current={active ? 'page' : undefined}
                                >
                                    {item.label}
                                </Link>
                            );
                        })}
                    </nav>
                    <div className="flex items-center gap-2.5 justify-self-end">
                        <span className="bm-pill bm-pill-blue">{roleLabel[user.role]}</span>
                        <Link href="/logout" method="post" as="button" className="bm-ghost">
                            Keluar
                        </Link>
                    </div>
                </div>

                <div className="mx-auto flex max-w-[1320px] justify-center px-4 pt-3 pb-3.5">
                    <div className="flex h-[54px] w-full max-w-[780px] items-center gap-1 rounded-full border border-line-strong bg-[#0a0a16] px-1.5">
                        <button
                            type="button"
                            className="bm-icon-btn"
                            aria-label="Kembali"
                            onClick={() => history.back()}
                        >
                            <svg className="bm-ico" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
                                <path d="M15 18l-6-6 6-6" />
                            </svg>
                        </button>
                        <button
                            type="button"
                            className="bm-icon-btn"
                            aria-label="Muat ulang"
                            onClick={() => router.reload()}
                        >
                            <svg
                                className={cx('bm-ico', leaving && 'bm-spin')}
                                width="18"
                                height="18"
                                viewBox="0 0 24 24"
                                aria-hidden="true"
                            >
                                <path d="M20 12a8 8 0 1 1-2.34-5.66" />
                                <path d="M20 4v5h-5" />
                            </svg>
                        </button>
                        <span aria-hidden="true" className="mx-1.5 h-[22px] w-px flex-none bg-line" />
                        <svg
                            className="bm-ico text-azure-text"
                            width="15"
                            height="15"
                            viewBox="0 0 24 24"
                            aria-hidden="true"
                        >
                            <rect x="5" y="11" width="14" height="9" rx="2" />
                            <path d="M8 11V8a4 4 0 0 1 8 0v3" />
                        </svg>
                        <div className="flex min-w-0 flex-1 items-center gap-2 pl-1">
                            {leaving ? (
                                <span className="font-mono text-sm text-dim">memuat…</span>
                            ) : (
                                <>
                                    <span key={page.url} className="bm-url min-w-0 truncate font-mono text-sm">
                                        liliang://erp{page.url}
                                    </span>
                                    <span className="bm-caret" aria-hidden="true" />
                                </>
                            )}
                        </div>
                        <span className="hidden items-center gap-2 px-3.5 font-mono text-xs whitespace-nowrap text-muted sm:inline-flex">
                            <span className="bm-lamp" />
                            PostgreSQL
                        </span>
                    </div>
                </div>

                {loads > 0 && (
                    <div
                        key={loads}
                        aria-hidden="true"
                        className="bm-progress absolute inset-x-0 -bottom-px h-0.5 bg-[linear-gradient(90deg,#E05BFF,#7C5CFF,#2F8BFF)] shadow-[0_0_14px_rgba(124,92,255,0.8)]"
                    />
                )}
            </header>

            <main className="mx-auto w-full max-w-[1320px] flex-1 px-4 pt-9 pb-18">
                <div
                    key={path}
                    className={cx(leaving ? 'bm-leave' : direction.current === 'left' ? 'bm-in-left' : 'bm-in-right')}
                >
                    {children}
                </div>
            </main>

            <footer className="border-t border-[#14142a]">
                <div className="mx-auto flex max-w-[1320px] flex-wrap items-center justify-center gap-x-6 gap-y-2 px-4 py-3 font-mono text-xs text-muted">
                    <span className="inline-flex items-center gap-2">
                        <span className="bm-lamp" />
                        AI-01 rule-based
                    </span>
                    <span className="inline-flex items-center gap-2">
                        <span className="bm-lamp" />
                        AI-02 BM25
                    </span>
                    <span className="inline-flex items-center gap-2">
                        <span className="bm-lamp bm-lamp-violet" />
                        AI-03 · AI-04 sintetis
                    </span>
                </div>
            </footer>
        </div>
    );
}
