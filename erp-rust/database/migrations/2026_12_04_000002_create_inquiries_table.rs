use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("inquiries", |table| {
            table.id();
            table.foreign_id("user_id").constrained();
            table.string("customer_ref").length(80);
            table.text("requirement");
            table.string("status").length(20).default("new").index();
            table.timestamps();
        })
        .await
}
