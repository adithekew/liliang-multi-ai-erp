use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("products", |table| {
            table.id();
            table.string("sku").length(90).unique();
            table.string("name").length(400);
            table.text("description").nullable();
            table.string("profile").nullable();
            table.text("application").nullable();
            table.string("source_ref").length(60);
            table.timestamps();
        })
        .await
}
