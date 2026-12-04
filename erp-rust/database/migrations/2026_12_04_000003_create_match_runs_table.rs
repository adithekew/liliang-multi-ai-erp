use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("match_runs", |table| {
            table.id();
            table.foreign_id("inquiry_id").constrained().cascade_on_delete();
            table.foreign_id("user_id").constrained();
            table.string("method").length(60);
            table.big_integer("latency_ms");
            table.integer("candidate_count");
            table.timestamps();
        })
        .await
}
