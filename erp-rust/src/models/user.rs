use laravel::auth::{Authenticatable, RememberToken};
use laravel::hash::PasswordHash;
use laravel::mail::Address;
use laravel::model::{Faker, IntoCreate, create, factory, model};
use laravel::prelude::*;
use laravel::time::Timestamp;
use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, Enum)]
#[serde(rename_all = "snake_case")]
pub enum Role {
    Admin,
    Sales,
    Technical,
    Manager,
    Gudang,
}

impl Role {
    pub const ALL: [Role; 5] = [Role::Sales, Role::Technical, Role::Manager, Role::Gudang, Role::Admin];

    pub fn slug(self) -> &'static str {
        match self {
            Role::Admin => "admin",
            Role::Sales => "sales",
            Role::Technical => "technical",
            Role::Manager => "manager",
            Role::Gudang => "gudang",
        }
    }

    pub fn label(self) -> &'static str {
        match self {
            Role::Admin => "Admin",
            Role::Sales => "Sales",
            Role::Technical => "Technical",
            Role::Manager => "Manager Operasional",
            Role::Gudang => "Gudang",
        }
    }
}

#[model]
#[derive(Authenticatable)]
pub struct User {
    pub id: i64,
    pub name: String,
    pub email: String,
    #[default]
    pub role: Role,
    pub email_verified_at: Option<Timestamp>,
    #[serde(skip)]
    pub password: PasswordHash,
    #[serde(skip)]
    pub legacy_password_hash: Option<String>,
    #[serde(skip)]
    pub remember_token: Option<RememberToken>,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}

impl User {
    pub fn is_any(&self, roles: &[Role]) -> bool {
        roles.contains(&self.role)
    }
}

impl From<&User> for Address {
    fn from(user: &User) -> Self {
        Address::new(&user.email).with_name(&user.name)
    }
}

#[factory(User)]
pub struct UserFactory;

impl UserFactory {
    fn definition(fake: &mut Faker) -> impl IntoCreate<User> {
        create!(User {
            name: fake.name(),
            email: fake.unique().email(),
            role: Role::Sales,
            email_verified_at: laravel::now(),
            password: "password",
        })
    }

    pub fn role(self, role: Role) -> Self {
        self.state(move |user, _| user.role(role))
    }
}
