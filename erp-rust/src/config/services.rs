use laravel::config::Section;

#[derive(Debug, Clone, Section)]
pub struct Sentry {
    #[env("SENTRY_DSN")]
    pub dsn: Option<String>,
}

/// Local-only seeding. Without `SEED_PASSWORD`, the seeder skips the role accounts.
#[derive(Debug, Clone, Section)]
pub struct Seeding {
    #[env("SEED_PASSWORD")]
    pub password: Option<String>,
}
