# Path parameters

A parameter with the same name as a `{value}` in the path reads that value. Create
`paths.blood`:

```rust
--8<-- "examples/tutorial/paths.blood:name"
```

`get_greetings_by_name` answers `GET /greetings/{name}`, and `name` receives the text.

## Numbers with rules

A path value is a `str`, a `u64`, or a `u64` with a rule. A rule is part of a type. Add to
`paths.blood`:

```rust
--8<-- "examples/tutorial/paths.blood:shelf"
```

`type ShelfNumber = u64 where ...` is a *refined type*. A `ShelfNumber` outside 1 to 9 cannot
exist, so the handler does not check it again.

List both handlers in `main.blood`:

```rust
--8<-- "examples/tutorial/main.blood:path-routes"
```

## Try it

```sh
curl -i http://127.0.0.1:8080/greetings/ada
curl -i http://127.0.0.1:8080/shelves/4
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

"hello, ada"
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

"shelf 4 is on floor 2"
```

A value that breaks its rule never reaches the handler:

```sh
curl -i http://127.0.0.1:8080/shelves/12
curl -i http://127.0.0.1:8080/shelves/four
```

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"shelf: expected ShelfNumber (1 <= self && self <= 9), found 12"}
```

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"shelf: expected a whole number, found four"}
```

## A path the name cannot say

A name has no `-`, and each `_` starts a new segment. State such a path, or another success
status, on the access parameter:

```rust
--8<-- "examples/shop/document_tests.blood:stated-route"
```

This answers `POST /api/v1/order-items` with `202`. The name still gives the method. Both keys
may be left out; see [the reference](../reference/bloody.md#route).

## Limits

!!! warning "Path text is not percent-decoded"
    A `str` from the path arrives as the client wrote it. Query values are decoded; path values
    are not.

    ```sh
    curl http://127.0.0.1:8080/greetings/a%20b
    ```

    ```json
    "hello, a%20b"
    ```

- A `u64` from the path stops at 9223372036854775807, the largest number a database stores.
- A path value cannot have another type, such as `u32` or a `str` with a rule.
- `/greetings/ada/` is a different path from `/greetings/ada`, and answers `404`.

Next: [query parameters](query-parameters.md).
