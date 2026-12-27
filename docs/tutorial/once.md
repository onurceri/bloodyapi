# Safe retries with Once

A client that hears nothing back sends its request again. For "record that I read 20 pages",
that would count the pages twice. Take `_once: bloody.Once` when doing the work twice would
hurt. Create `logs.blood`:

```rust
--8<-- "examples/tutorial/logs.blood"
```

`bloody.Id` is a `u64` that a database can store. Add the table and the route:

```rust
--8<-- "examples/tutorial/main.blood:logs-migration"
```

```rust
--8<-- "examples/tutorial/main.blood:log-route"
```

The client must now send an `Idempotency-Key` header: a text of 1 to 255 bytes, new for each
thing it means to do, and the same when it tries again.

## Try it

Without a key:

```sh
curl -i -X POST http://127.0.0.1:8080/logs \
  -H "Authorization: Bearer $TOKEN" -d '{"book":1,"pages":20}'
```

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"Idempotency-Key: expected a header of 1 to 255 bytes, new for each request you mean to make"}
```

With a key, then the same request again:

```sh
curl -i -X POST http://127.0.0.1:8080/logs -H "Authorization: Bearer $TOKEN" \
  -H 'Idempotency-Key: monday' -d '{"book":1,"pages":20}'
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"id":1,"book":1,"pages":20}
```

```http
HTTP/1.1 201 Created
Idempotency-Replayed: true
Content-Type: application/json

{"id":1,"book":1,"pages":20}
```

The handler did not run the second time. The same key with another body is refused:

```json
{"title":"Unprocessable Content","status":422,"code":"key_reused","detail":"this key was used for a different request"}
```

## What is kept

The key, the handler's SQL and the answer are **one transaction**. An error answer (`4xx` or
`500`) or a crash undoes all of it and frees the key, so the client can try again:

```sh
curl -X POST http://127.0.0.1:8080/logs -H "Authorization: Bearer $TOKEN" \
  -H 'Idempotency-Key: tuesday' -d '{"book":9,"pages":20}'
curl -X POST http://127.0.0.1:8080/logs -H "Authorization: Bearer $TOKEN" \
  -H 'Idempotency-Key: tuesday' -d '{"book":2,"pages":20}'
```

```json
{"title":"Not Found","status":404,"code":"no_such_book","detail":"The library has no book with this id."}
{"id":2,"book":2,"pages":20}
```

A kept answer lasts one day. Keys belong to one user. A repeat that arrives while the first request
is still running waits for it.

!!! warning "Your database only"
    `Once` cannot take back an email or a payment that the handler sent. A crash after sending
    and before the transaction ends will send it again.

## The wiring

`Once` works because of two things that `bloody new` set up:

- `bloody.once.migration(2)` and `bloody.once.SqlReplies` store the keys.
- `bloody.once.transact` in `Routes` visits the routes again inside a transaction.

Provide every layer that uses SQL inside `all_routes`, or its writes stay outside the
transaction. See the [`bloody.once` reference](../reference/once.md).

`bloody check` reports a signed-in `post_` handler that takes no `Once`. If a repeat is truly
harmless, write `// repeats: <why>` above the handler.

Next: [roles](roles.md).
