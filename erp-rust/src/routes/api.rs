use laravel::prelude::*;

use crate::http::handlers::preview;

pub fn routes(route: &mut Router) {
    route.get("/preview", preview::index);
}
