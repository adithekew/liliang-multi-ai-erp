use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("physical_stocks", |table| {
            table.id();
            table.foreign_id("product_id").unique().constrained().cascade_on_delete();
            table.string("product_type").length(40);
            table.decimal("qty_packages", 18, 3);
            table.string("package_uom").length(20);
            table.decimal("package_content", 18, 3).nullable();
            table.string("content_uom").length(10).nullable();
            table.string("dispatch_uom_status").length(30);
            table.string("confirmation_status").length(40);
            table.string("source_sha256").length(64);
            table.timestamp("confirmed_at").nullable();
            table.timestamps();
        })
        .await
}
