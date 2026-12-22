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
pub fn post_orders(user: bloody.CurrentUser, _once: bloody.Once, input: NewOrder) -> Order
    needs { Orders } fails { OrderError, sql.Error }
{
    Orders.place(user.id(), input)?
}
```

| In the signature | What you get |
|---|---|
| `post_orders` | `POST /orders`, answering `201` |
| `user: bloody.CurrentUser` | `401` without a session, before the body is read |
| `_once: bloody.Once` | a repeated request answers again without a second order |
| `Quantity` | `422` that names the field and its rule; `minimum` and `maximum` in the document |
| `needs { Orders }` | what the endpoint touches, in the document and replaceable in tests |
| `fails { OrderError }` | each error's status and code, in the answer and the document |
| `fails { sql.Error }` | a plain `500` for the caller and the reason in your log |

Leave the access out and the build stops:

```text
`get_orders_by_id` does not state who may call it. Add `user: bloody.CurrentUser`
to require a session, or `_access: bloody.Public` to let anyone call it
```

## Start a project

Install [Blood 0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19), then build the
`bloody` command and put it on your `PATH`:

```sh
git clone https://github.com/onurceri/bloodyapi && cd bloodyapi
blood pkg lock
blood build bloody.cli.main -o ~/.local/bin/bloody
```

```sh
bloody new journal && cd journal
blood run journal.main
```

You get accounts, a SQLite database, an example feature, tests and an `AGENTS.md`. Open
<http://127.0.0.1:8080/docs>.

`bloody check` type-checks, runs the tests and finds what a compiler cannot:

```text
notes.blood:24: repeatable_post: a repeated `post_notes` does its work twice; take `_once: bloody.Once`, or write `// repeats: <why that is fine>` above it
```

## Try the example

From the same folder:

```sh
blood run shop.main
```

Open <http://127.0.0.1:8080/docs>, or create an account and use the `token` it returns:

```sh
curl -X POST http://127.0.0.1:8080/users \
  -d '{"email":"ada@example.com","password":"correct horse"}'

curl -X POST http://127.0.0.1:8080/orders \
  -H 'Authorization: Bearer <token>' -H 'Idempotency-Key: my-first-order' \
  -d '{"item":"tea","quantity":2}'
```

The example keeps its data in `shop.db`.

The [guide](docs/guide.md) covers every rule. [`examples/shop`](examples/shop) is a whole app
with tests. Coding agents should start with [AGENTS.md](AGENTS.md).

## What works today

- Routes, path values, query structs and JSON bodies, checked against their types
- Required access on every handler
- One error format: problem details with a stable `code`
- OpenAPI 3.1 at `/openapi.json` and Swagger UI at `/docs` (loaded from a CDN)
- Accounts and sessions in your database with `bloody.auth`, with a limit on password guesses
- Idempotency keys with `bloody.once`, and lists in pages
- `bloody new` and `bloody check`, with `--json` for agents
- Tests of the whole app in memory, database included, with no socket

Not here yet: limits by client address and an MCP server.

## License

[MIT](LICENSE)
