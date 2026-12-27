# Postgres

`bloody.auth`, `bloody.once` and `bloody.jobs` work on PostgreSQL as they do on SQLite, and
several server and worker processes can share one database. Your project changes its
dependencies, its `main` and its migrations. CI tests it with PostgreSQL 16.

!!! warning
    Blood's TLS is unaudited.

    Blood's SCRAM password authentication is unaudited, also without TLS.

The code here is from [`examples/postgres`](https://github.com/onurceri/bloodyapi/tree/main/examples/postgres),
the app of [background jobs](jobs.md) on Postgres.

## Dependencies and grants

Add these to `package.blood`:

```rust
--8<-- "examples/postgres/package.blood:deps"
```

`sql.pg` is the database layer. `pg` reads the URL, so that you can set the pool size. Add these
two grants to `grants` in `workspace.blood`:

```rust
Grant { via: ["sql.pg", "tls"], caps: [.Fs] }
Grant { via: ["pg", "tls.io"], caps: [.Fs, .Net] }
```

Then run `blood pkg lock`. Your package's `caps` need `.Clock`, `.Fs`, `.Net` and `.Random`. A
project from `bloody new` has them.

## `main`

Provide `sql.pg.Open` where you had `sql.sqlite.Open`, and leave out the `PRAGMA` line. `main` now
also needs `std.sys.Dns` and `std.sys.TlsRoots`:

```rust
--8<-- "examples/postgres/main.blood:main"
```

`DATABASE` is now a URL, such as `postgres://myapi:secret@127.0.0.1:5432/myapi`. It holds a
password, so do not log it. Keep the database on the same machine or on a private network: by
default the connection is not encrypted when the server does not offer TLS.

## Migrations

Pass `.Postgres` to Bloody's migrations, and write your own tables for Postgres:

```rust
--8<-- "examples/postgres/main.blood:migrations"
```

- An id that the database numbers is `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`.
  `INTEGER PRIMARY KEY` numbers nothing in Postgres.
- `INTEGER` holds 32 bits. Use `BIGINT` for ids, and for columns that refer to them.

Without `.Postgres`, `bloody.jobs` fails at start and `bloody.auth` fails at the first sign-up.

Tests on `sql.sqlite.MemoryWith` still need SQLite's text. To keep them, give your `migrations` a
parameter `dialect: sql.Dialect = .Sqlite`, pass it on to Bloody's migrations, choose your own
text by it, and call `migrations(sql.Db.dialect())` in `main`.

This starts a new database. It does not move the data of a SQLite file.

## Pool size

A server process handles one request at a time and a worker runs one job at a time, so each needs
few connections. `max_size` is the most one process opens; the default is 10. All your processes
together must stay below the server's `max_connections`, which is 100 by default.

## Several processes

- Give each server process its own `PORT`, and put all of them behind your
  [proxy](deploying.md#a-proxy-for-tls).
- When they start together and there is a migration to run, one can stop with an error. Start it
  again. A supervisor does this for you.
- Keep the machines' clocks in step. Sessions, kept answers and jobs are timed by the clock of the
  process.

## What differs from SQLite

- After a statement fails inside a transaction, such as a `Once` handler's, Postgres refuses the
  rest of it, and the request answers `500`. Do not catch a `UniqueViolation` there; write
  `ON CONFLICT`.
- Text cannot hold a zero byte. A request that stores one answers `500`.

## Test Bloody's own Postgres code

In Bloody's repository, the tests run when `BLOODY_PG_URL` names a server, and pass without
doing anything when it is not set. Each test creates a database and drops it:

```sh
BLOODY_PG_URL=postgres://bloody@127.0.0.1:5432/bloody blood test examples/postgres/postgres_tests.blood
```
