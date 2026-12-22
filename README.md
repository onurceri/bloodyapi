# Bloody

An API framework for [Blood](https://github.com/anomalyco/blood). Write a function; its
signature becomes the route, the access rule, the input checks, the error answers and the
OpenAPI document.

> **Early and experimental.** Bloody needs Blood 0.0.19. Blood is pre-alpha and its
> cryptography is unaudited, so do not run this in production.

```rust
pub type Quantity = u32 where 1 <= self && self <= 100

/// Place an order
@derive(bloody.Route)
pub fn post_orders(user: bloody.CurrentUser, input: NewOrder) -> Order
    needs { Orders } fails { OrderError }
{
    Orders.place(user.id(), input)?
}
```

| In the signature | What you get |
|---|---|
| `post_orders` | `POST /orders`, answering `201` |
| `user: bloody.CurrentUser` | `401` without a session, before the body is read |
| `Quantity` | `422` that names the field and its rule; `minimum` and `maximum` in the document |
| `needs { Orders }` | what the endpoint touches, in the document and replaceable in tests |
| `fails { OrderError }` | each error's status and code, in the answer and the document |

Leave the access out and the build stops:

```text
`get_orders_by_id` does not state who may call it. Add `user: bloody.CurrentUser`
to require a session, or `_access: bloody.Public` to let anyone call it
```

## Try the example

Install [Blood 0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19), then:

```sh
git clone https://github.com/onurceri/bloodyapi && cd bloodyapi
blood pkg lock
blood run shop.main
```

Open <http://127.0.0.1:8080/docs>, or:

```sh
curl -X POST http://127.0.0.1:8080/orders \
  -H 'Authorization: Bearer demo' -d '{"item":"tea","quantity":2}'
```

The [guide](docs/guide.md) covers every rule. [`examples/shop`](examples/shop) is a whole app
with tests. Coding agents should start with [AGENTS.md](AGENTS.md).

## What works today

- Routes, path values, query structs and JSON bodies, checked against their types
- Required access on every handler
- One error format: problem details with a stable `code`
- OpenAPI 3.1 at `/openapi.json` and Swagger UI at `/docs` (loaded from a CDN)
- Tests of the whole app in memory, with no socket

Not here yet: built-in session storage and login, a database layer, pagination, idempotency
keys, rate limits, the `bloody` command and an MCP server.

## License

[MIT](LICENSE)
