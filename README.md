<div align="center">

<img src="docs/assets/icon.png" width="160" alt="Bloody: a smiling red drop between two curly braces">

# Bloody

**Bloody strict APIs from plain functions.**

An API framework for [Blood](https://github.com/anomalyco/blood). Write a function.<br>
Its signature is the contract.

[![CI](https://github.com/onurceri/bloodyapi/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/onurceri/bloodyapi/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Blood 0.0.25](https://img.shields.io/badge/Blood-0.0.25-d7263d)](https://github.com/anomalyco/blood/releases/tag/v0.0.25)
[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange)](#status-and-limits)

**[Documentation](https://onurceri.github.io/bloodyapi/)** · **[Release notes](https://onurceri.github.io/bloodyapi/about/release-notes/)**

[Quick start](#quick-start) · [Tutorial](https://onurceri.github.io/bloodyapi/tutorial/) · [Reference](https://onurceri.github.io/bloodyapi/reference/) · [Example app](examples/shop) · [For coding agents](AGENTS.md)

</div>

> [!WARNING]
> **Not for production yet.** Blood is pre-alpha and its cryptography is unaudited. Bloody is just as young.

## One function, one endpoint

```rust
pub type Quantity = u32 where 1 <= self && self <= 100

@derive(std.Json)
pub struct NewOrder {
    pub item: str,
    pub quantity: Quantity,
}

@derive(Copy, bloody.Error)
pub enum OrderError {
    /// The item has no stock left.
    @bloody.Error(status: 409)
    OutOfStock,
}

/// Place an order
@derive(bloody.Route)
pub fn post_orders(user: bloody.CurrentUser, _once: bloody.Once, input: NewOrder) -> Order
    needs { Orders } fails { OrderError, sql.Error }
{
    Orders.place(user.id(), input)?
}
```

There is no schema file and no error handler to keep in step. List the function once with `Route_for_post_orders(mut call)`, and Bloody reads the rest from its signature:

| You write | You get |
|---|---|
| `post_orders` | `POST /orders`, answering `201` |
| `user: bloody.CurrentUser` | `401` without a session, before the input is checked |
| `_once: bloody.Once` | a repeated request gets the first answer, not a second order |
| `input: NewOrder` | a checked JSON body, with `minimum` and `maximum` in the document |
| `needs { Orders }` | what the endpoint touches, in the document and replaceable in tests |
| `fails { OrderError }` | each error's status and code, in the answer and the document |
| `fails { sql.Error }` | a plain `500` for the caller, and the reason in your log |

### Ask for 500 teas

The answer, with line breaks added:

```json
{
  "title": "Unprocessable Content",
  "status": 422,
  "code": "bad_input",
  "detail": "quantity: expected Quantity (1 <= self && self <= 100)"
}
```

### Ask for more coffee than there is

```json
{
  "title": "Conflict",
  "status": 409,
  "code": "out_of_stock",
  "detail": "The item has no stock left."
}
```

### Forget to say who may call it

A handler that does not state its access stops the build. The compiler tells you what to write:

```text
`post_orders` does not state who may call it. Add `user: bloody.CurrentUser` to
require a session, or `_access: bloody.Public` to let anyone call it
```

## Quick start

**1.** Install [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) (Linux, or macOS on Apple silicon).

**2.** Build the `bloody` command. `~/.local/bin` must be on your `PATH`:

```sh
git clone --branch v0.5.1 https://github.com/onurceri/bloodyapi && cd bloodyapi
blood pkg lock
blood build bloody.cli.main -o ~/.local/bin/bloody
```

**3.** Start a project, in any folder outside the clone:

```sh
cd ..
bloody new journal && cd journal
bloody check
blood run journal.main
```

Open <http://127.0.0.1:8080/docs>. You have accounts, a SQLite database, a notes feature with tests, and an `AGENTS.md`.

**4.** Create an account, then write a note with the `token` it returns:

```sh
curl -X POST http://127.0.0.1:8080/users \
  -d '{"email":"ada@example.com","password":"correct horse"}'

curl -X POST http://127.0.0.1:8080/notes \
  -H 'Authorization: Bearer <token>' -H 'Idempotency-Key: first-note' \
  -d '{"text":"hello"}'
```

```json
{"id":1,"text":"hello"}
```

For the orders shown above, run `blood run shop.main` in the clone. Set `PORT` if 8080 is taken.

**Next:** the [tutorial](https://onurceri.github.io/bloodyapi/tutorial/) builds a small library API from here, one idea at a time. New to Blood? Start with the [short primer](https://onurceri.github.io/bloodyapi/how-to/blood-primer/).

**In VS Code,** [Bloodier](https://marketplace.visualstudio.com/items?itemName=bloodier.bloodier) adds highlighting, formatting and compiler errors as you type for Blood code. It comes from the author of Bloody, and it is optional.

## `bloody check`

Some mistakes compile. `bloody check` type-checks, runs your tests, then looks for four of them: a handler that is not served, a `POST` that is unsafe to repeat, a handler that ignores its user, and a renamed field that the document cannot see.

```text
notes.blood:24: repeatable_post: a repeated `post_notes` does its work twice; take
`_once: bloody.Once`, or write `// repeats: <why that is fine>` above it
```

**Coding agents** can use `bloody check --json`. Each finding has a file, a line and a message that says what to write. New projects come with an `AGENTS.md` that explains how to add an endpoint. See [the rules](https://onurceri.github.io/bloodyapi/reference/cli/#the-rules) and [working with coding agents](https://onurceri.github.io/bloodyapi/how-to/coding-agents/).

## What is included

| Package | Holds |
|---|---|
| [`bloody`](https://onurceri.github.io/bloodyapi/reference/bloody/) | routes, access, input checks, errors, pages, CORS, OpenAPI 3.1 at `/openapi.json`, Swagger UI at `/docs`, and a server that stops cleanly |
| [`bloody.auth`](https://onurceri.github.io/bloodyapi/reference/auth/) *(optional)* | accounts and sessions in your database, Argon2id passwords, a limit on password guesses |
| [`bloody.once`](https://onurceri.github.io/bloodyapi/reference/once/) *(optional)* | idempotency keys: the key, your SQL and the answer share one transaction |
| [`bloody.jobs`](https://onurceri.github.io/bloodyapi/reference/jobs/) *(optional)* | background jobs written in the same transaction as your data, run at least once by a second process |

Tests call the whole app in memory, database included, with no socket. See [testing](https://onurceri.github.io/bloodyapi/tutorial/testing/).

## Make it yours

The core knows nothing about its add-ons. They use the same openings that you can use.

- **[Your own sessions](https://onurceri.github.io/bloodyapi/how-to/sessions/).** Leave out `bloody.auth` and provide a layer that verifies a JWT or asks another service.
- **[Roles and ownership](https://onurceri.github.io/bloodyapi/tutorial/roles/).** Write a function that returns a type nothing else makes, such as `Admin`. Code that takes an `Admin` cannot run without the check.
- **[Anything else over HTTP](https://onurceri.github.io/bloodyapi/how-to/http-routes/).** Wrap the app in a layer to add plain routes or change every answer.

## Why it is small

Blood already ships HTTP, SQL and JSON, and Bloody builds on them. It adds only what most APIs need and an ordinary function cannot do. If a Blood release covers something here, ours goes.

## Status and limits

Bloody works with Blood 0.0.25, and its API may still change. Know these limits before you start:

- A handler that divides by zero or overflows a number stops the whole server, because Blood ends the process. Give inputs bounds, and run the server under something that restarts it.
- Requests are handled one at a time. Each sign-in spends about 10 ms on hashing the password, so a flood of them slows everyone down.
- `bloody.auth` has no password reset yet. A password change needs the current password.
- There are no limits by client address, because Blood does not give handlers that address. Put a proxy in front for this and for TLS.
- Someone who knows an email can lock its owner out of signing in for up to 15 minutes, by using up the password guesses.
- `bloody.Once` covers your database only. It cannot take back an email or a payment.

The documentation has [every limit](https://onurceri.github.io/bloodyapi/about/limits/) and a page on [deploying](https://onurceri.github.io/bloodyapi/how-to/deploying/).

## Contributing

Issues and pull requests are welcome. Read [AGENTS.md](AGENTS.md) first: it maps the code and is just as useful to people. Before you open a pull request, run this in the clone:

```sh
blood pkg lock
blood build bloody.cli.main -o .blood/bloody
.blood/bloody check
blood run embed.main -- --check
```

To report a vulnerability, see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). The icon was generated with Nano Banana 3.
