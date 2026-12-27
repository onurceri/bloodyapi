# `bloody.once`

Optional. Stores the keys and answers of [`bloody.Once`](bloody.md#once) handlers in your SQL
database. Source:
[`once/once.blood`](https://github.com/onurceri/bloodyapi/blob/main/once/once.blood).

## `migration`

```rust
pub fn migration(version: i64, dialect: sql.Dialect = .Sqlite) -> sql.Migration
```

Creates the table `replies`. For [Postgres](../how-to/postgres.md), pass `.Postgres`.

## `transact`

```rust
pub fn transact(mut call: bloody.Call, visit: |u64, mut bloody.Call| -> ()) needs { sql.Db }
```

Call it at the end of your app's `routes`. When the matched handler takes `bloody.Once`, it
opens a write transaction and calls `visit` to go through the routes again. `visit` must provide
`sql.InTx(tx)` around the same routes. For other handlers it does nothing.

```rust
--8<-- "examples/tutorial/main.blood:layer"
```

An error answer or a failure rolls the transaction back and frees the key. Without `transact`, a
`Once` handler answers `500` and the log says:

```text
bloody: /logs: this handler takes `bloody.Once`, but the app's routes never call `bloody.once.transact`
```

## `SqlReplies`

```rust
pub layer SqlReplies: bloody.Replies needs { sql.Db, std.sys.Clock }
```

Keeps each answer for one day. It must run on the transaction's `sql.Db`, so provide it inside
the list of routes that `visit` goes through.

## The protocol

| Request | Answer |
|---|---|
| no `Idempotency-Key`, or empty, or over 255 bytes | `422 bad_input` |
| a new key | the handler runs; a success is kept |
| the same key and the same request | the first answer, with `Idempotency-Replayed: true` |
| the same key and another request | `422 key_reused` |

"The same request" means the same method, path, query and body bytes. Keys belong to one user
and count across all endpoints. Spaces around the key are removed.

A request that arrives while another with its key is still running waits for it, also when the two
reach different server processes. It then reads the kept answer, or does the work if the first one
failed.

Only answers below `400` are kept. A replay is sent with `Content-Type: application/json`.
