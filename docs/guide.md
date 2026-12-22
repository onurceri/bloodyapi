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

Your app says where sessions live by providing `bloody.Sessions`:

```rust
pub layer DemoSessions: bloody.Sessions {
    fn user_of(token: str) -> Option<u64> { ... }
}
```

The token comes from `Authorization: Bearer <token>` or a cookie named `session`. Only Bloody
can build a `CurrentUser`, so a handler cannot be handed a made-up one.

`CurrentUser` proves who is calling, not what they own. Pass `user.id()` to your service and
look records up by owner.

## Take input

- **Path:** a parameter with the same name as the `{value}`: `str`, `u64` or a refined `u64`.
- **Query:** on `GET` and `DELETE`, a struct with `@derive(bloody.Query)`. Its fields are `str`,
  `u64` or a refined `u64`, and all are required.
- **Body:** on `POST`, `PUT` and `PATCH`, a struct with `@derive(std.Json)`.

Put rules in types, and they hold everywhere the type is used:

```rust
pub type PageSize = u64 where 1 <= self && self <= 50
```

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

`code` comes from the variant's name, so renaming a variant changes your API. A handler has at
most one error enum. Values inside a variant are never sent to the caller.

## Assemble and serve

List each route once. The same list drives routing and the document.

```rust
pub layer Shop: bloody.Api needs { Orders, bloody.Sessions } {
    fn routes(mut call: bloody.Call) {
        Route_for_post_orders(mut call)
        Route_for_get_orders(mut call)
    }
}
```

Then provide it and call `http.serve`, as [`main.blood`](../examples/shop/main.blood) does.
A route missing from this list is not served, and nothing warns you yet.

## Test

Provide test layers and call the app in memory. See
[`orders_tests.blood`](../examples/shop/orders_tests.blood).
