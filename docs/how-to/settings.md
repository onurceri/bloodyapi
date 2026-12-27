# Settings and running

## Environment variables

| Variable | Means | When unset |
|---|---|---|
| `PORT` | the port, 1 to 65535 | `8080` |
| `HOST` | `127.0.0.1` for this machine only, `0.0.0.0` to accept others | `127.0.0.1` |
| `WORKERS` | how many requests are handled at once, 1 to 64 | one for each CPU, at least 2 and at most 8 |
| `DATABASE` | the SQLite file | `app.db` |

`bloody.serve` reads `PORT`, `HOST` and `WORKERS`. `DATABASE` is read by your own `main`, so you can change
it there.

`HOST` takes those two values only. The server speaks plain HTTP; put a
[proxy](deploying.md) in front for TLS.

## Run

```sh
blood run tutorial.main
```

For anything longer than a try, build a binary and run that:

```sh
blood build tutorial.main -o app
PORT=8000 ./app
```

!!! note
    Stopping `blood run` with a signal to its process can leave the server running. A built
    binary is the server itself.

## Messages at start

| Message | Exit code |
|---|---|
| `tutorial: http://127.0.0.1:8080/docs` | the server is running |
| ``tutorial: PORT must be 1 to 65535, not `99999` `` | `2` |
| ``tutorial: HOST must be `127.0.0.1` or `0.0.0.0`, not `localhost` `` | `2` |
| ``tutorial: WORKERS must be 1 to 64, not `0` `` | `2` |
| `tutorial: port 8080 is not free` | `1` |

A database that cannot be opened or migrated ends `main` with `1` and the error's name, such as
`tutorial: Error.Connection`.

## Shutdown

`SIGTERM` and Ctrl-C stop new connections and let requests under way finish, for up to 5
seconds. The exit code is `0`.

## Workers

Each worker handles one request at a time, on a thread of its own, so a password hash or a slow
query delays only the connections that worker holds. A connection stays with the worker that
took it: a kept-alive connection waits while its worker runs a slow handler, even when others
are idle.

`bloody.serve` needs `std.tasks.Tasks` to run them, so `main` provides `std.tasks.PoolTasks`.

SQLite takes one writer at a time. The other writes wait up to 5 seconds, then fail with `500`.
`sql.sqlite.Open(file, .{ readers: 8 })` gives reads connections of their own, so they do not
wait for a write.

## Durability

`main` runs `PRAGMA synchronous = FULL`, so an answered write survives a power cut. Keep that
line:

```rust
--8<-- "examples/shop/main.blood:serve"
```

The name given to `bloody.serve` is only used in these messages. `bloody.App(title, version)`
sets the title and version of the [API document](../reference/openapi.md).

## Logs

The server writes to standard error its address at start, and one line for each server failure:

```text
bloody: /entries: Error.NotFound
```

`bloody.AccessLog` adds a line for each request: method, path, status and time taken. Provide it
inside `bloody.App`; a new project does.

```rust
provide { bloody.App("Shop", "0.1.0") } {
    provide { bloody.AccessLog, std.tasks.PoolTasks } { bloody.serve("shop") }
}
```

```text
POST /orders 201 3ms
```

Headers, the query and the body are never written. Bytes of the path that are not visible ASCII
are percent-encoded. A request that Blood's server refuses itself, such as malformed HTTP, has
no line.

## Server limits

These come from Blood's HTTP server, and `bloody.serve` does not let you change them.

| Limit | Value | The client reads |
|---|---|---|
| request body | 1 MiB | plain `413` |
| request head too large | | plain `431`, or `414` for the address |
| malformed HTTP | | plain `400` |
| idle connection | 60 seconds | the connection closes |
