import { Form, Head, usePage } from '@inertiajs/react';

import PageHeader from '@/components/PageHeader';
import AppLayout from '@/layouts/AppLayout';
import { roleLabel } from '@/lib/ui';
import type { Role, User } from '@/types/inertia';

export default function Users({ users, roles }: { users: User[]; roles: { value: Role; label: string }[] }) {
    const { flash } = usePage();

    return (
        <div className="bm-stagger flex flex-col gap-[26px]">
            <Head title="Admin" />
            <PageHeader
                title="Admin"
                aside={flash.toast && <span className="bm-pill bm-pill-ok">{flash.toast}</span>}
            />

            <div className="flex flex-wrap items-start gap-5">
                <section className="bm-panel min-w-0 flex-[999_1_520px] p-2">
                    <ul className="flex flex-col">
                        {users.map((user) => (
                            <li key={user.id} className="bm-row">
                                <span className="min-w-0 flex-1 truncate text-sm">{user.name}</span>
                                <span className="hidden min-w-0 flex-1 truncate font-mono text-xs text-muted sm:block">
                                    {user.email}
                                </span>
                                <span className="bm-pill bm-pill-blue">{roleLabel[user.role]}</span>
                            </li>
                        ))}
                    </ul>
                </section>

                <section className="bm-panel min-w-0 flex-[1_1_320px] p-6">
                    <h2 className="bm-display mb-5 text-[22px] font-semibold">Akun baru</h2>
                    <Form action="/admin/users" method="post" resetOnSuccess className="flex flex-col gap-4">
                        {({ errors, processing }) => (
                            <>
                                {(
                                    [
                                        ['name', 'Nama', 'text'],
                                        ['email', 'Email', 'email'],
                                        ['password', 'Password', 'password'],
                                    ] as const
                                ).map(([name, label, type]) => (
                                    <div key={name} className="flex flex-col gap-2">
                                        <label htmlFor={`new-${name}`} className="bm-label">
                                            {label}
                                        </label>
                                        <input
                                            id={`new-${name}`}
                                            name={name}
                                            type={type}
                                            required
                                            className="bm-input"
                                        />
                                        {errors[name] && <p className="text-sm text-warn">{errors[name]}</p>}
                                    </div>
                                ))}
                                <div className="flex flex-col gap-2">
                                    <label htmlFor="new-role" className="bm-label">
                                        Peran
                                    </label>
                                    <select id="new-role" name="role" defaultValue="sales" className="bm-input">
                                        {roles.map((role) => (
                                            <option key={role.value} value={role.value}>
                                                {role.label}
                                            </option>
                                        ))}
                                    </select>
                                </div>
                                <button type="submit" className="bm-btn self-start" disabled={processing}>
                                    Buat akun
                                </button>
                            </>
                        )}
                    </Form>
                </section>
            </div>
        </div>
    );
}

Users.layout = AppLayout;
