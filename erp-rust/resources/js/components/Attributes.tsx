import { attributeRows } from '@/lib/usePreview';
import { cx } from '@/lib/ui';
import type { Requirement } from '@/types/inertia';

export default function Attributes({ requirement }: { requirement: Requirement | null | undefined }) {
    return (
        <dl className="flex flex-col">
            {attributeRows(requirement).map(({ label, value }) => (
                <div
                    key={label}
                    className="flex items-baseline justify-between gap-4 border-b border-dashed border-line py-2.5"
                >
                    <dt className="text-sm text-muted">{label}</dt>
                    <dd className={cx('bm-val', !value && 'bm-val-unknown')}>{value ?? 'UNKNOWN'}</dd>
                </div>
            ))}
        </dl>
    );
}
