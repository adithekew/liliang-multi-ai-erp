import { Head, router } from '@inertiajs/react';
import { type FormEvent, useState } from 'react';

import PageHeader from '@/components/PageHeader';
import AppLayout from '@/layouts/AppLayout';
import { cx } from '@/lib/ui';

interface Product {
    id: number;
    sku: string;
    name: string;
    profile: string | null;
    application: string | null;
    form: string;
    source_ref: string;
    stock: { packages: string; uom: string; status: string } | null;
}

function packages(value: string): string {
    return Number(value).toLocaleString('id-ID', { maximumFractionDigits: 3 });
}

const PACKS: [string, string, string][] = [
    ['Powder', '300 g', 'per unit'],
    ['Paste', '200 ml', 'per botol'],
    ['Liquid', '500 ml', 'per dirigen'],
    ['Jenis lain', 'Pending', 'belum ditetapkan'],
];

export default function Katalog({ products, total, q }: { products: Product[]; total: number; q: string }) {
    const [search, setSearch] = useState(q);

    function submit(event: FormEvent) {
        event.preventDefault();
        router.get('/katalog', search.trim() ? { q: search.trim() } : {}, { preserveState: true });
    }

    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title="Katalog & Stok" />
            <PageHeader
                title="Katalog & Stok"
                aside={<span className="font-mono text-xs text-dim">{total} SKU</span>}
            />

            <div className="grid grid-cols-[repeat(auto-fit,minmax(min(200px,100%),1fr))] gap-3">
                {PACKS.map(([type, size, unit]) => (
                    <div key={type} className="bm-panel flex items-baseline justify-between gap-3 px-5 py-4">
                        <span className="flex flex-col gap-1">
                            <span className="bm-label">{type}</span>
                            <span className="text-[13px] text-muted">{unit}</span>
                        </span>
                        <span className="bm-display text-[28px] font-semibold">{size}</span>
                    </div>
                ))}
            </div>

            <section className="bm-panel flex flex-col gap-4 p-6">
                <form onSubmit={submit} className="flex max-w-[520px] items-end gap-2.5">
                    <div className="flex flex-1 flex-col gap-2">
                        <label htmlFor="catalog-search" className="bm-label">
                            Cari
                        </label>
                        <input
                            id="catalog-search"
                            type="search"
                            value={search}
                            onChange={(event) => setSearch(event.target.value)}
                            placeholder="SKU atau nama"
                            className="bm-input"
                        />
                    </div>
                    <button type="submit" className="bm-ghost">
                        Cari
                    </button>
                </form>

                <div className="overflow-x-auto">
                    <div role="table" aria-label="Katalog produk" className="min-w-[760px]">
                        <div
                            role="row"
                            className="bm-table-row bm-label grid-cols-[160px_minmax(220px,2fr)_140px_110px_140px] pt-1 text-[11px]"
                        >
                            <span role="columnheader">SKU</span>
                            <span role="columnheader">Produk</span>
                            <span role="columnheader">Aplikasi</span>
                            <span role="columnheader">Bentuk</span>
                            <span role="columnheader">Stok fisik</span>
                        </div>
                        {products.map((product) => (
                            <div
                                key={product.id}
                                role="row"
                                className="bm-table-row grid-cols-[160px_minmax(220px,2fr)_140px_110px_140px]"
                            >
                                <span role="cell" className="font-mono text-[13px]">
                                    {product.sku}
                                </span>
                                <span role="cell" className="truncate">
                                    {product.name}
                                </span>
                                <span role="cell" className="truncate text-muted">
                                    {product.application ?? '—'}
                                </span>
                                <span
                                    role="cell"
                                    className={cx('font-mono text-[13px]', product.form === 'UNKNOWN' && 'text-warn')}
                                >
                                    {product.form}
                                </span>
                                <span role="cell" className="font-mono text-[13px]">
                                    {product.stock ? (
                                        <span className={Number(product.stock.packages) > 0 ? '' : 'text-dim'}>
                                            {packages(product.stock.packages)} {product.stock.uom.toLowerCase()}
                                        </span>
                                    ) : (
                                        <span className="bm-pill bm-pill-dim">belum dicek</span>
                                    )}
                                </span>
                            </div>
                        ))}
                        {products.length === 0 && <p className="py-5 text-sm text-muted">Tidak ditemukan.</p>}
                    </div>
                </div>
            </section>
        </div>
    );
}

Katalog.layout = AppLayout;
