# Query parameters

The query is the part of an address after `?`. On `GET` and `DELETE`, a handler reads it into a
struct that derives `bloody.Query`. Each field is one parameter. Create `estimates.blood`:

```rust
--8<-- "examples/tutorial/estimates.blood"
```

| Field | In the query |
|---|---|
| `pages: Pages` | required, a number that fits its rule |
| `per_hour: Speed = 30` | may be left out; then it is 30 |
| `weekend: bool = false` | `true` or `false`, nothing else |
| `label: Option<str>` | may be left out; then it is `.None` |

A default must be a plain literal, such as `30`.

The rules are not only for the caller. `pages + per_hour - 1` cannot overflow and `per_hour`
cannot be zero, because of them.

!!! warning "Give numbers bounds"
    A handler that divides by zero or overflows a number stops the whole server, because Blood
    ends the process. See [limits](../about/limits.md).

Add to `all_routes`:

```rust
--8<-- "examples/tutorial/main.blood:query-route"
```

## Try it

```sh
curl -i 'http://127.0.0.1:8080/estimates?pages=300'
curl -i 'http://127.0.0.1:8080/estimates?pages=300&per_hour=40&weekend=true&label=holiday'
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

"10 hours, 5 days"
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

"holiday: 8 hours, 1 days"
```

What is missing or wrong is named:

```sh
curl 'http://127.0.0.1:8080/estimates'
curl 'http://127.0.0.1:8080/estimates?pages=9000'
curl 'http://127.0.0.1:8080/estimates?pages=300&weekend=yes'
```

```json
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"pages: expected a value, found nothing","field":"pages"}
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"pages: expected Pages (1 <= self && self <= 5000), found 9000","field":"pages"}
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"weekend: expected `true` or `false`, found yes","field":"weekend"}
```

Parameters that the struct does not have are ignored. If a name with one value comes twice, the
first one counts.

## Lists, names and optional values

Create `search.blood`. It uses `Genre` from the [next page](request-bodies.md), so add that
page's `reviews.blood` first, or copy the enum:

```rust
--8<-- "examples/tutorial/search.blood"
```

| Field | In the query |
|---|---|
| `genre: Option<Genre>` | one of the enum's names, as `std.Json` writes them |
| `tag: Vec<Word>` | the key repeated, `tag=a&tag=b`; empty when left out |
| `year: Option<i64>` | a whole number, may be negative |

Add to `all_routes`:

```rust
--8<-- "examples/tutorial/main.blood:search-route"
```

```sh
curl 'http://127.0.0.1:8080/search?genre=Poetry'
```

```json
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"genre: expected one of `Fiction`, `History`, `Science`, found Poetry","field":"genre"}
```

A field can be `str`, `u64`, `i64`, `bool`, a `str` or `u64` with a rule, or an enum of plain
names that derives `std.Json`; or an `Option` or a `Vec` of one of these.

## Headers

A parameter marked with a header's name is read from that header:

```rust
--8<-- "examples/shop/document_tests.blood:header"
```

A `str` must be there, or the answer is `422`. An `Option<str>` may be left out. The session token
and `Idempotency-Key` need no parameter of this kind: `bloody.CurrentUser` and `bloody.Once` read
them.

Next: [request bodies](request-bodies.md).
