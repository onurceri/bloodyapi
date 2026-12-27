# Release notes

The versions are [tags](https://github.com/onurceri/bloodyapi/tags) in the repository.

## 0.6.0 (2026-12-27)

**New**

- Requests are handled on several threads, so a slow one no longer holds up the rest. `WORKERS` sets
  how many: one for each CPU, 2 to 8, when unset.
- [Postgres](../how-to/postgres.md) for `bloody.auth`, `bloody.once` and `bloody.jobs`, also with
  several servers. Blood's TLS and SCRAM are unaudited.
- A handler can state its path and success status: `@bloody.Route(path: "/order-items", status: 202)`.
- A handler can read request headers: `@bloody.Route(header: "X-Source") source: str`.
- Query fields can be `i64`, a `str` with a rule, an enum, and an `Option` or a `Vec` of any type a
  query reads.
- A refused input is named in `field`, beside `detail`.
- `bloody.AccessLog` writes one line for each request. New projects have it.
- The API document names its types, so that client generators can too. It no longer lists the
  services a handler needs in its description; `x-needs` still does.

**Changed**

- `bloody.serve` needs `std.tasks.Tasks`. Provide `std.tasks.PoolTasks` in `main`.
- A `str` in the path is percent-decoded. Remove your own decoding.
- A bad input to a `bloody.Once` handler is refused before its key is read.
- `bloody.Endpoint` has a new field, `schemas`, and `bloody.list` a new argument. `query_number`,
  `query_bool`, `optional_text` and `optional_number` are gone. Only code that calls these directly
  is affected.

**Fixed**

- With several servers, a sign-in with the old password could keep its session through a password
  change.

To upgrade a project, change the tag of every Bloody package in `package.blood` to `v0.6.0` and run
`blood pkg lock`. Then write `provide { std.tasks.PoolTasks } { bloody.serve("name") }` in `main`. Open
SQLite with `.{ readers: 8 }`, so that reads do not wait for writes. Your database does not change.

## 0.5.1 (2026-12-27)

- Bloody works with Blood 0.0.25. What you write with Bloody does not change.

To upgrade a project, install Blood 0.0.25, change the tag of every Bloody package in
`package.blood` to `v0.5.1` and run `blood pkg lock`. Your database does not change. Blood now keeps
its cache outside the project, so you can delete the project's old `.blood` folder.

## 0.5.0 (2026-12-23)

- `bloody.auth` has `PUT /password`. It takes the current and the new password, ends every
  session of the user and answers a new one. The tables do not change.
- `bloody.auth.routes` adds it. An app that already has its own `PUT /password` then has two,
  which is a route conflict: remove yours, or list the `bloody.auth` routes you want by name.
- There is still no password reset.
- A new optional package, `bloody.jobs`: background jobs written to your SQLite database in the
  same transaction as your data, run at least once by a second process of your program, with five
  attempts. See [background jobs](../how-to/jobs.md). `examples/jobs` shows it.
- The systemd unit in [deploying](../how-to/deploying.md) no longer gives up after five crashes in
  ten seconds.

To upgrade a project, change the tag of every Bloody package in `package.blood` to `v0.5.0` and run
`blood pkg lock`. Your database does not change unless you add `bloody.jobs`.

## 0.4.3 (2026-12-23)

- `bloody check` no longer says that a handler ignores its user when the handler's `needs` or
  `fails` spans several lines.
- `bloody new` says that a refused name may belong to a package.
- New projects are formatted with [Bloodier](https://github.com/onurceri/bloodier), and their
  `AGENTS.md` links to this site.
- This documentation site.
- The starter is embedded by a Blood program; building Bloody no longer uses Python.

## 0.4.2 (2026-12-23)

- The OpenAPI document stays valid and true for rules with `||`, for enums and for comments
  with special characters.
- Emails with spaces or control characters are refused.
- `bloody new` compiles the project before it says that it is ready.
- CI runs on Linux too.
- A security policy, and more limits stated.

## 0.4.1 (2026-12-23)

- Only the first line of a doc comment is the summary of an endpoint.
- Any sign-in that fails answers `401`.
- The starter and the shop example set `PRAGMA synchronous = FULL`, so writes survive a power
  cut.
- A new README and an icon.

## 0.4.0 (2026-12-23)

- `bloody.serve`, with `PORT` and `HOST`, and a clean stop on `SIGTERM` and Ctrl-C.
- `bloody.Cors` for web pages on other origins.
- How to extend Bloody is documented.

## 0.3.0 (2026-12-23)

- A handler may fail with several error enums, so a role check is an ordinary function.
- `bloody.Query` reads `bool` and `Option` fields.

## 0.2.0 (2026-12-22)

- A repeatable request's work and answer are kept in one transaction. A crash or a failed write
  no longer blocks its key for a day, and a `500` is no longer replayed.
- Path and query numbers stop at the largest `i64`.
- `bloody check` finds renamed JSON fields.

## 0.1.0 (2026-12-22)

The first version: routes, access, input checks, errors and OpenAPI from signatures; accounts
(`bloody.auth`); idempotency keys and pages; a starter project; `bloody new` and `bloody check`.
