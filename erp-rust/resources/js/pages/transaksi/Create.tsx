import { Form, Head } from '@inertiajs/react';
import { useState } from 'react';

import Attributes from '@/components/Attributes';
import PageHeader from '@/components/PageHeader';
import AppLayout from '@/layouts/AppLayout';
import { usePreview } from '@/lib/usePreview';

export default function Create({ requirement }: { requirement: string }) {
    const [text, setText] = useState(requirement);
    const preview = usePreview(text);

    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title="Inquiry baru" />
            <PageHeader eyebrow="Sales" title="Inquiry baru" />

            <div className="flex flex-wrap items-start gap-5">
                <Form
                    action="/transaksi"
                    method="post"
                    className="bm-panel flex min-w-0 flex-[999_1_520px] flex-col gap-5 p-6"
                >
                    {({ errors, processing }) => (
                        <>
                            <div className="flex flex-col gap-2">
                                <label htmlFor="requirement" className="bm-label">
                                    Kebutuhan
                                </label>
                                <textarea
                                    id="requirement"
                                    name="requirement"
                                    rows={4}
                                    required
                                    minLength={5}
                                    maxLength={3000}
                                    value={text}
                                    onChange={(event) => setText(event.target.value)}
                                    className="bm-input resize-y"
                                />
                                {errors.requirement && <p className="text-sm text-warn">{errors.requirement}</p>}
                            </div>
                            <div className="flex flex-col gap-2">
                                <label htmlFor="customer_ref" className="bm-label">
                                    Pelanggan
                                </label>
                                <input
                                    id="customer_ref"
                                    name="customer_ref"
                                    maxLength={80}
                                    placeholder="ANON"
                                    className="bm-input"
                                />
                                {errors.customer_ref && <p className="text-sm text-warn">{errors.customer_ref}</p>}
                            </div>
                            <button type="submit" className="bm-btn self-start" disabled={processing}>
                                Simpan
                            </button>
                        </>
                    )}
                </Form>

                <section className="bm-panel flex min-w-0 flex-[1_1_300px] flex-col gap-3 p-6">
                    <h2 className="bm-label text-ink">AI-01</h2>
                    <Attributes requirement={preview?.requirement} />
                </section>
            </div>
        </div>
    );
}

Create.layout = AppLayout;
