use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("match_candidates", |table| {
            table.id();
            table.foreign_id("match_run_id").constrained().cascade_on_delete();
            table.foreign_id("product_id").constrained();
            table.integer("rank");
            table.double("score");
            table.string("product_form").length(20);
            table.json("explanation");
            table.timestamps();

            table.unique(["match_run_id", "rank"]);
        })
        .await
}
