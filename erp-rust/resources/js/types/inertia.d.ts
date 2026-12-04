import '@inertiajs/core';

export type Role = 'admin' | 'sales' | 'technical' | 'manager' | 'gudang';

export type InquiryStatus = 'new' | 'matched' | 'no_match' | 'tech_reviewed' | 'approved' | 'returned';

export interface User {
    id: number;
    name: string;
    email: string;
    role: Role;
}

export interface InquirySummary {
    id: number;
    status: InquiryStatus;
    next_role: Role;
    customer_ref: string;
    requirement: string | null;
    created_at: string;
}

export interface Requirement {
    flavor: string | null;
    application: string | null;
    form: string | null;
    flavors: string[];
    applications: string[];
    forms: string[];
}

export interface Candidate {
    rank: number;
    sku: string;
    name: string;
    score: number;
    product_form: string;
    explanation: {
        matched_terms: string[];
        flavor_match: boolean;
        application_match: boolean;
        form_match: boolean;
    };
}

declare module '@inertiajs/core' {
    export interface InertiaConfig {
        sharedPageProps: {
            name: string;
            auth: { user: User | null };
            status: string | null;
        };
        flashDataType: {
            boot?: boolean;
            toast?: string;
        };
    }
}
