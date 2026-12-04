use laravel::auth::{Authenticate, RedirectIfAuthenticated};
use laravel::prelude::*;

use crate::http::handlers::admin::users;
use crate::http::handlers::auth::sessions;
use crate::http::handlers::{ai_lab, beranda, inquiries, inquiry_matches, products, reports, welcome};

pub fn routes(route: &mut Router) {
    route.get("/", welcome::show);

    route.middleware(RedirectIfAuthenticated).group(|route| {
        route.get("/login", sessions::create);
        route.post("/login", sessions::store);
    });

    route.middleware(Authenticate).group(|route| {
        route.get("/beranda", beranda::show);

        route.get("/transaksi", inquiries::index);
        route.get("/transaksi/baru", inquiries::create);
        route.post("/transaksi", inquiries::store);
        route.get("/transaksi/{inquiry}", inquiries::show);
        route.post("/transaksi/{inquiry}/match", inquiry_matches::store);

        route.get("/katalog", products::index);
        route.get("/ai-lab", ai_lab::show);
        route.get("/laporan", reports::index);

        route.get("/admin/users", users::index);
        route.post("/admin/users", users::store);

        route.post("/logout", sessions::destroy);
    });

    route.fallback(async || laravel::abort(404));
}
