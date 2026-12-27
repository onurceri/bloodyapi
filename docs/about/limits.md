# Limits

Bloody works with Blood 0.0.25, and its API may still change. Know these before you start.

## The server

- A handler that divides by zero or overflows a number stops the whole server, because Blood
  ends the process. Give inputs bounds, and run the server under a
  [supervisor](../how-to/deploying.md#a-supervisor).
- A [worker](../how-to/settings.md#workers) handles one request at a time. A kept-alive
  connection waits while its own worker runs a slow handler.
- Password hashing is slow on purpose, so many sign-ins at once slow everyone down.
- SQLite takes one writer at a time, and a `bloody.Once` handler holds it while it runs. A write
  that waits more than 5 seconds fails with `500`.
- It speaks plain HTTP. Put a proxy in front for TLS.
- A body is at most 1 MiB.
- There are no limits by client address, because Blood does not give handlers that address.
- With SQLite, run one server for one database. [Postgres](../how-to/postgres.md) allows several,
  through Blood's unaudited driver.

## Accounts

- There is no password reset. A change needs a session and the current password.
- Someone who knows an email can keep its owner from signing in for up to 15 minutes, by using
  up the password tries. That also stops the owner from changing the password.
- `POST /users` tells whether an email has an account.
- There are no roles. Write [a function](../tutorial/roles.md).

## Inputs and answers

- A path value is `str`, `u64` or a refined `u64`. Query fields are flat: see their
  [types](../reference/bloody.md#query). An enum or a `str` with a rule takes no default there.
- A path with an encoded slash, `%2F`, matches no route.
- Only the first bad input is reported.
- A header is read as `str`, with no rule. A handler cannot set response headers. A
  [layer](../how-to/http-routes.md) can change answers from outside.
- Bodies and answers are JSON. There are no forms or file uploads.
- Refusals by Blood's server, such as for malformed HTTP, are plain text without a `code`.

## The API document

- Rules on length are checked but do not show. Bounds on numbers do.
- `/docs` loads Swagger UI from a CDN.

## Once

- `bloody.Once` covers your database only. It cannot take back an email or a payment.
- A kept answer lasts one day.

## Jobs

- [`bloody.jobs`](../reference/jobs.md) runs a job at least once, not exactly once. A job must
  finish within 5 minutes, and after a crash it waits up to 5 minutes. With SQLite, a slow
  transaction inside a job makes the API's writes wait.

## The check command

- Its [rules](../reference/cli.md#the-rules) read text, not types.
- It says `not ok` for a project with no tests.

## Platforms

What Blood 0.0.25 supports, among them macOS on Apple silicon and Linux. Bloody's CI tests
every change on Linux. Releases are tested on macOS by hand.
