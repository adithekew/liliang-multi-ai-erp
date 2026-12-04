import { Form, Head, Link } from '@inertiajs/react';

import Brand from '@/components/Brand';
import Topo from '@/components/Topo';

export default function Login() {
    return (
        <div className="relative flex min-h-dvh flex-col items-center justify-center gap-8 overflow-hidden px-4 py-12">
            <Head title="Masuk" />
            <Topo corner={false} className="opacity-60" />
            <div
                aria-hidden="true"
                className="absolute inset-0 bg-[radial-gradient(ellipse_40%_45%_at_50%_50%,rgba(5,5,11,0.95)_0%,rgba(5,5,11,0.6)_60%,rgba(5,5,11,0)_100%)]"
            />

            <Link href="/" className="relative">
                <Brand />
            </Link>

            <div className="bm-boot relative w-full max-w-[420px] rounded-[22px] border border-line-strong bg-[#0a0a16] p-8 shadow-[0_40px_120px_rgba(76,60,255,0.25)]">
                <h1 className="bm-display mb-7 text-center text-4xl font-bold tracking-[-0.03em]">Masuk</h1>

                <Form action="/login" method="post" resetOnError={['password']} className="flex flex-col gap-5">
                    {({ errors, processing }) => (
                        <>
                            <div className="flex flex-col gap-2">
                                <label htmlFor="email" className="bm-label">
                                    Email
                                </label>
                                <input
                                    id="email"
                                    name="email"
                                    type="email"
                                    autoComplete="email"
                                    autoFocus
                                    required
                                    className="bm-input"
                                />
                                {errors.email && <p className="text-sm text-warn">{errors.email}</p>}
                            </div>
                            <div className="flex flex-col gap-2">
                                <label htmlFor="password" className="bm-label">
                                    Password
                                </label>
                                <input
                                    id="password"
                                    name="password"
                                    type="password"
                                    autoComplete="current-password"
                                    required
                                    className="bm-input"
                                />
                                {errors.password && <p className="text-sm text-warn">{errors.password}</p>}
                            </div>
                            <label className="flex min-h-11 items-center gap-3 text-sm text-muted">
                                <input type="checkbox" name="remember" value="1" className="size-4 accent-azure" />
                                Ingat saya
                            </label>
                            <button type="submit" className="bm-cta w-full" disabled={processing}>
                                Masuk
                            </button>
                        </>
                    )}
                </Form>
            </div>
        </div>
    );
}
