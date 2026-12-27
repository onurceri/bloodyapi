# `bloody.auth`

Optional. Accounts and sessions in your SQL database. Source:
[`auth/auth.blood`](https://github.com/onurceri/bloodyapi/blob/main/auth/auth.blood).

!!! warning
    Blood's cryptography is unaudited. Treat this package as experimental.

## Set up

1. Put `bloody.auth.migration(<version>)` in your migrations.
2. Call `bloody.auth.routes(mut call)` in your routes.
3. Provide `bloody.auth.SqlSessions`.

## `migration`

```rust
pub fn migration(version: i64, dialect: sql.Dialect = .Sqlite) -> sql.Migration
```

Creates the tables `users`, `sessions` and `sign_in_attempts`. Choose the version. Your tables
can refer to `users(id)`. For [Postgres](../how-to/postgres.md), pass `.Postgres`.

## `routes`

```rust
pub fn routes(mut call: bloody.Call) needs { bloody.Sessions, sql.Db, std.sys.Clock, std.sys.Random }
```

Adds the four endpoints below. To replace one, list the others by name, such as
`bloody.auth.Route_for_post_users(mut call)`.

## Endpoints

| Handler | Route | Access | Body | Success |
|---|---|---|---|---|
| `post_users` | `POST /users` | public | `Credentials` | `201` `Session` |
| `post_sessions` | `POST /sessions` | public | `SignIn` | `201` `Session` |
| `delete_sessions` | `DELETE /sessions` | signed in | | `204`, all sessions of the user end |
| `put_password` | `PUT /password` | signed in | `PasswordChange` | `200` `Session`, all other sessions of the user end |

```rust
pub fn post_users(_access: bloody.Public, input: Credentials) -> Session
pub fn post_sessions(_access: bloody.Public, input: SignIn) -> Session
pub fn delete_sessions(user: bloody.CurrentUser)
pub fn put_password(user: bloody.CurrentUser, input: PasswordChange) -> Session
```

`post_users`, `post_sessions` and `put_password` also need `sql.Db`, `std.sys.Clock` and `std.sys.Random`, and
can fail with `AuthError`, `bloody.Unavailable` and `sql.Error`.

## Types

```rust
pub type Email = str where 3 <= self.len() && self.len() <= 254
pub type Password = str where 8 <= self.len() && self.len() <= 256

pub struct Credentials { pub email: Email, pub password: Password }
pub struct SignIn { pub email: str, pub password: str }
pub struct PasswordChange { pub current_password: str, pub new_password: Password }
pub struct Session { pub token: str, pub user: u64, pub expires_at: i64 }
```

Lengths are in bytes. `expires_at` is in seconds since 1970. `SignIn` and
`current_password` have no rules: what cannot belong to an account is answered as wrong.

## `AuthError`

| Variant | Status | `code` |
|---|---|---|
| `InvalidEmail` | 422 | `invalid_email` |
| `EmailTaken` | 409 | `email_taken` |
| `WrongCredentials` | 401 | `wrong_credentials` |
| `TooManyAttempts` | 429 | `too_many_attempts` |

## `SqlSessions`

```rust
pub layer SqlSessions: bloody.Sessions needs { sql.Db, std.sys.Clock }
```

Looks tokens up in the database.

## Behaviour

| Subject | Value |
|---|---|
| email | trimmed, then lowercased; one `@` with text on both sides; no spaces or control characters |
| password hash | Argon2id, 19 MiB, 2 passes, 1 lane, a salt for each account |
| token | 32 random bytes as 64 hex characters; only its BLAKE3 hash is stored |
| session length | 30 days |
| guess limit | 10 tries for one email, sign-ins and password changes together, then `429` until 15 minutes after the first; a success clears the count |
| unknown email | the same answer and the same hashing work as a wrong password |
| taken email | `POST /users` says so with `409` |
| password change | the new password, the end of all sessions and the new session are one transaction; of two changes from the same password, only one succeeds; a sign-in with the old password that meets a change does not get a session that outlives it |
