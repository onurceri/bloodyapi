# Errors

An error is an enum that derives `bloody.Error`. Each variant states its HTTP status. Create
`books.blood`, with a fixed catalog for now:

```rust
--8<-- "examples/tutorial/books.blood"
```

- `fails { BookError }` says that the function can fail, and how.
- `fail BookError.NoSuchBook { id }` ends the function with that error.
- `find_book(id)?` passes an error on to the caller of the handler.
- A variant's doc comment is the `detail` that clients read.
- A variant's name in `snake_case` is the `code`. Renaming a variant changes your API.
- Values inside a variant, such as `id`, are never sent to the client.

Add to `all_routes`:

```rust
--8<-- "examples/tutorial/main.blood:error-route"
```

## Try it

```sh
curl -i http://127.0.0.1:8080/books/1
curl -i http://127.0.0.1:8080/books/3
curl -i http://127.0.0.1:8080/books/9
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"id":1,"title":"Dune"}
```

```http
HTTP/1.1 410 Gone
Content-Type: application/problem+json

{"title":"Gone","status":410,"code":"withdrawn","detail":"This book is not lent any more."}
```

```http
HTTP/1.1 404 Not Found
Content-Type: application/problem+json

{"title":"Not Found","status":404,"code":"no_such_book","detail":"The library has no book with this id."}
```

This format is [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) problem details with a `code`
field. Clients should read `code`, not `detail`.

When one input is at fault, such an answer of Bloody's own also has a `field`; see
[the errors page](../reference/errors.md).

You write no error handler. The status must be from 400 to 599. A handler may fail with several
enums, and the API document lists them all.

## Server failures

A handler may also fail with `sql.Error` or `bloody.Unavailable`. Both mean that the server
failed. The client reads a plain `500`, and the reason goes to standard error:

```json
{"title":"Internal Server Error","status":500,"code":"internal","detail":"the server could not answer; try again later"}
```

```text
bloody: /entries: Error.NotFound
```

Every status the framework sends is on the [errors page](../reference/errors.md).

Next: [accounts](accounts.md).
