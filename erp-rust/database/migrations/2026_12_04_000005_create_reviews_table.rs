use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("reviews", |table| {
            table.id();
            table.foreign_id("match_run_id").constrained().cascade_on_delete();
            table.foreign_id("product_id").constrained();
            table.foreign_id("user_id").constrained();
            table.string("decision").length(20);
            table.small_integer("label");
            table.text("note");
            table.timestamps();

            table.index(["match_run_id", "product_id"]);
        })
        .await
}
