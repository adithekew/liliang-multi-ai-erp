use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("audit_events", |table| {
            table.id();
            table.foreign_id("user_id").nullable().constrained().null_on_delete();
            table.string("actor_role").length(20);
            table.string("action").length(60).index();
            table.string("entity").length(40);
            table.string("entity_id").length(40);
            table.json("before_state");
            table.json("after_state");
            table.string("payload_sha256").length(64);
            table.timestamps();

            table.index(["entity", "entity_id"]);
        })
        .await
}
