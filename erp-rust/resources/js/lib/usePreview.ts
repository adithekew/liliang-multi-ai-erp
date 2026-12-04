import { useEffect, useState } from 'react';

import type { Candidate, Requirement } from '@/types/inertia';

export interface Preview {
    requirement: Requirement;
    candidates: Candidate[];
}

/** Live AI-01 / AI-02 reading of free text against the public demo catalog. */
export function usePreview(text: string): Preview | null {
    const [preview, setPreview] = useState<Preview | null>(null);

    useEffect(() => {
        const controller = new AbortController();
        const timer = window.setTimeout(() => {
            fetch(`/api/preview?q=${encodeURIComponent(text)}`, {
                headers: { Accept: 'application/json' },
                signal: controller.signal,
            })
                .then((response) => (response.ok ? (response.json() as Promise<Preview>) : null))
                .then((data) => data && setPreview(data))
                .catch(() => undefined);
        }, 180);

        return () => {
            window.clearTimeout(timer);
            controller.abort();
        };
    }, [text]);

    return preview;
}

export function attributeRows(requirement: Requirement | null | undefined): { label: string; value: string | null }[] {
    return [
        { label: 'Rasa', value: requirement?.flavor ?? null },
        { label: 'Aplikasi', value: requirement?.applications.join(', ') || null },
        { label: 'Bentuk', value: requirement?.form ?? null },
        { label: 'Halal', value: null },
        { label: 'Regulasi', value: null },
    ];
}
