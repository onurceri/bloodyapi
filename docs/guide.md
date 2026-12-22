# Guide

The code here comes from [`examples/shop`](../examples/shop).

## Name the route

A handler is a function with `@derive(bloody.Route)`. Its name is its method and path.

| Function | Route | Success |
|---|---|---|
| `get_orders` | `GET /orders` | `200` |
| `get_orders_by_id` | `GET /orders/{id}` | `200` |
| `post_orders` | `POST /orders` | `201` |
| `delete_orders_by_id`, returning nothing | `DELETE /orders/{id}` | `204` |

`put_` and `patch_` work the same way. The first line of the doc comment is the summary in the
document.

## State who may call it

Every handler takes exactly one of these:

- `user: bloody.CurrentUser` requires a session. `user.id()` is the signed-in user.
- `_access: bloody.Public` lets anyone call it.

The token comes from `Authorization: Bearer <token>`. Only Bloody can build a `CurrentUser`, so
a handler cannot be handed a made-up one.

`CurrentUser` proves who is calling, not what they own. Pass `user.id()` to your service and
look records up by owner.

## Add accounts

`bloody.auth` stores accounts and sessions in your SQL database. It takes three steps:

1. Put `bloody.auth.migration(1)` in your migrations.
2. Call `bloody.auth.routes(mut call)` in your routes.
3. Provide `bloody.auth.SqlSessions`.

| Route | Does |
|---|---|
| `POST /users` | creates an account and signs in |
| `POST /sessions` | signs in |
| `DELETE /sessions` | signs out of every session |

Passwords are hashed with Argon2id, and only a hash of each token is stored. Sessions last 30
days. `POST /users` tells the caller when an email is taken.

After 10 failed sign-ins for one email, further tries answer `429` until 15 minutes after the
first. Someone who knows an email can use this to keep its owner out for that time. Blood does
not give handlers the client's address, so limit by address in your proxy.

To replace one route, list the others by name instead of calling `routes`, for example
`bloody.auth.Route_for_post_users(mut call)`. To keep sessions elsewhere, provide your own
`bloody.Sessions`.

## Take input

- **Path:** a parameter with the same name as the `{value}`: `str`, `u64` or a refined `u64`.
- **Query:** on `GET` and `DELETE`, a struct with `@derive(bloody.Query)`. Its fields are `str`,
  `u64`, a refined `u64` or `bool`, each with or without a default, and `Option<str>` or
  `Option<u64>` for a filter the caller may leave out.
- **Body:** on `POST`, `PUT` and `PATCH`, a struct with `@derive(std.Json)`.

Put rules in types, and they hold everywhere the type is used:

```rust
pub type PageSize = u64 where 1 <= self && self <= 50
```

Bounds on numbers show in the document. Rules on length, such as `8 <= self.len()`, are checked
but do not show: Blood 0.0.19 does not pass their text on. The `422` then names the type only.

## Answer lists in pages

```rust
pub fn get_orders(user: bloody.CurrentUser, page: bloody.Page) -> bloody.Items<Order>
```

`bloody.Page` reads `?size=20&after=0`, with a size of at most 100. In SQL, ask for
`WHERE id > ${page.after} ORDER BY id LIMIT ${page.limit()}` and return
`bloody.Items.of(move rows, page, |row| row.id)`. The answer is `{"items": [...], "next": 20}`;
send `next` as the following `after` until it is `null`.

Path and query numbers stop at the largest `i64`, which is what databases store. For an id in a
body, use `bloody.Id` instead of `u64` to get the same limit.

## Make a request safe to repeat

Clients repeat requests after a timeout, and agents do it often. Take `_once: bloody.Once` when
doing the work twice would hurt:

```rust
pub fn post_orders(user: bloody.CurrentUser, _once: bloody.Once, input: NewOrder) -> Order
```

The caller must then send an `Idempotency-Key` header, new for each thing they mean to do.

| Repeat with the same key | Answer |
|---|---|
| same request, finished | the first answer, with `Idempotency-Replayed: true` |
| different request | `422 key_reused` |

The key, the handler's SQL and the answer are one transaction. A `4xx`, a `500` or a crash undoes
all of it and frees the key, so the caller can try again. A kept answer lasts a day. This covers
your database only: an email or a payment sent from the handler cannot be undone.

`bloody.once` stores this in SQL: add `bloody.once.migration(2)` to your migrations and call
`bloody.once.transact`, as shown in [Assemble and serve](#assemble-and-serve).

## Declare errors

```rust
@derive(Copy, bloody.Error)
pub enum OrderError {
    /// The item has no stock left.
    @bloody.Error(status: 409)
    OutOfStock,
}
```

A handler that fails with it answers:

```json
{"title":"Conflict","status":409,"code":"out_of_stock","detail":"The item has no stock left."}
```

`code` comes from the variant's name, so renaming a variant changes your API. A handler may
fail with several enums; the document lists them all. Values inside a variant are never sent to the caller.

A handler may also fail with `sql.Error` or `bloody.Unavailable`. Both mean the server failed:
the caller reads a plain `500`, and the reason goes to standard error.

## Check roles and ownership

There is nothing to learn here: a check is a function. Let it return a type that only it can
make, and ask for that type where the check matters.

```rust
pub struct Admin { priv id: u64 }

pub fn require_admin(user: bloody.CurrentUser) -> Admin needs { sql.Db } fails { AccessError, sql.Error }

priv fn set_stock(admin: Admin, item: str, stock: Stock) needs { sql.Db } fails { StockError, sql.Error }
```

A handler that forgets `require_admin` has no `Admin` to pass, so it does not compile. Its `403`
is in the document because `AccessError` is in its `fails`. The same shape covers tenants and
records with an owner. [`stock.blood`](../examples/shop/stock.blood) is the whole example.

## Assemble and serve

List each route once. The same list drives routing and the document.

```rust
priv fn all_routes(mut call: bloody.Call) needs { sql.Db, std.sys.Clock, std.sys.Random } {
    provide { SqlOrders, bloody.auth.SqlSessions, bloody.once.SqlReplies } {
        bloody.auth.routes(mut call)
        Route_for_post_orders(mut call)
        Route_for_get_orders(mut call)
    }
}

pub layer Shop: bloody.Api needs { sql.Db, std.sys.Clock, std.sys.Random } {
    fn routes(mut call: bloody.Call) {
        all_routes(mut call)
        bloody.once.transact(mut call, |tx, mut again| { provide { sql.InTx(tx) } { all_routes(mut again) } })
    }
}
```

`transact` visits the routes again inside a transaction when the handler takes `bloody.Once`, and
does nothing for other handlers. Provide every layer that uses SQL inside `all_routes`, or its
writes stay outside the transaction. Without `transact`, a `bloody.Once` handler answers `500`.

Then provide it and call `bloody.serve`, as [`main.blood`](../examples/shop/main.blood) does.
A route missing from this list is not served; `bloody check` finds it.

## Run it

| Variable | Means | When unset |
|---|---|---|
| `PORT` | the port | `8080` |
| `HOST` | `0.0.0.0` to accept other machines | `127.0.0.1` |
| `DATABASE` | the SQLite file; read in your `main` | `app.db` |

`main` sets `PRAGMA synchronous = FULL`, so an answered write survives a power cut. Keep that line.

`SIGTERM` and Ctrl-C let requests under way finish, then exit with `0`. Put a proxy such as Caddy
in front for TLS and for limits by client address.

To let a web page on another origin call the app, provide `bloody.Cors` inside `bloody.App`:

```rust
provide { bloody.App("Shop", "0.1.0") } {
    provide { bloody.Cors("https://shop.example") } { bloody.serve("shop") }
}
```

## Test

Provide an in-memory database and a test clock, then call the app with `http.call`. See
[`orders_tests.blood`](../examples/shop/orders_tests.blood).

## Check a project

`bloody check` runs `blood check`, then `blood test`, and reads your source for four problems:

| Rule | Means | To settle it |
|---|---|---|
| `unlisted_route` | a handler is in no `routes` list | add `Route_for_<name>(mut call)` |
| `repeatable_post` | a signed-in `POST` does its work again when repeated | take `bloody.Once`, or write `// repeats: <why that is fine>` above the handler |
| `unused_user` | a handler requires a user but never uses `user` | put the owner in the query, or name the parameter `_user` |
| `renamed_field` | `@std.Json(rename...)` changes a name that `/openapi.json` cannot see | name the field as callers should read it |

It exits `0` when all is well and `1` when not. `--json` prints one object with `ok`, `steps` and
`findings`. These rules read text, not types: they catch slips and do not prove that a query is
right. A test with a second user does.

## Extend

Bloody's core knows none of its add-ons. They use two openings, and so can you:

- **Your own sessions:** a layer for `bloody.Sessions`, whose `user_of(token)` answers a user id.
  Verify a JWT there, or ask another service. Leave out `bloody.auth`.
- **Anything else over HTTP:** a layer for `http.App` that needs `http.App`. It can add plain
  `http` routes, with ids from `bloody.OWN_ROUTES`, or change every answer, as `bloody.Cors` does.

[`extend_tests.blood`](../examples/shop/extend_tests.blood) does both.

## Blood notes

Things that cost time when you are new to Blood:

- A closure cannot declare `needs`, and a trait method cannot either. Pass services through a
  named function's `needs`.
- `catch { err => ... }` can use `err` only when one error type is left. Name the others first.
- `s.len()` counts bytes. For characters use `std.text.char_count(s)`.
- A length rule is a type too: `type Name = str where 1 <= self.len() && self.len() <= 50`.
- `sql"... ${value}"` sends `value` as a parameter, never as SQL text.
- `blood map std.text` lists a module, `blood show NAME` explains a definition and `blood guide TOPIC` a subject.
