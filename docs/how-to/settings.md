# Settings and running

## Environment variables

| Variable | Means | When unset |
|---|---|---|
| `PORT` | the port, 1 to 65535 | `8080` |
| `HOST` | `127.0.0.1` for this machine only, `0.0.0.0` to accept others | `127.0.0.1` |
| `DATABASE` | the SQLite file | `app.db` |

`bloody.serve` reads `PORT` and `HOST`. `DATABASE` is read by your own `main`, so you can change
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
| `tutorial: port 8080 is not free` | `1` |

A database that cannot be opened or migrated ends `main` with `1` and the error's name, such as
`tutorial: Error.Connection`.

## Shutdown

`SIGTERM` and Ctrl-C stop new connections and let requests under way finish, for up to 5
seconds. The exit code is `0`.

## Durability

`main` runs `PRAGMA synchronous = FULL`, so an answered write survives a power cut. Keep that
line:

```rust
--8<-- "examples/shop/main.blood:serve"
```

The name given to `bloody.serve` is only used in these messages. `bloody.App(title, version)`
sets the title and version of the [API document](../reference/openapi.md).

## Logs

The server writes no request log. It writes to standard error its address at start, and one line
for each server failure:

```text
bloody: /entries: Error.NotFound
```

## Server limits

These come from Blood's HTTP server, and `bloody.serve` does not let you change them.

| Limit | Value | The client reads |
|---|---|---|
| request body | 1 MiB | plain `413` |
| request head too large | | plain `431`, or `414` for the address |
| malformed HTTP | | plain `400` |
| idle connection | 60 seconds | the connection closes |

Requests are handled one at a time.
