# `bloody`

The core package. Source:
[`bloody/`](https://github.com/onurceri/bloodyapi/tree/main/bloody).

## `Route`

```rust
pub trait Route { fn route(mut call: Call) }
```

`@derive(bloody.Route)` on a function makes it a handler. It writes
`Route_for_<name>(mut call: bloody.Call)`, which you put in the app's [`Api`](#api).

**Name.** `<method>_<segments>`. The method is `get`, `post`, `put`, `patch` or `delete`. Each
`_word` is a path segment. `_by_name` is the value `{name}`. So
`get_authors_by_author_books` is `GET /authors/{author}/books`. A name of a path value is one
word, because `_` separates segments.

**Stated path and status.** The access parameter may carry
`@bloody.Route(path: "/order-items/{id}", status: 202)`. Both keys may be left out. The name
still gives the method, and with a `path` it needs nothing else: `get`, `post`. A path starts with
`/`; each segment is a `{name}` of a parameter, or letters, digits and `-._~`. A status is from
200 to 299.

**Access.** Exactly one parameter of type `bloody.CurrentUser` or `bloody.Public`.

**Needs and fails.** A handler may declare `needs`. It may `fail` with enums that derive
`bloody.Error`, with `sql.Error` and with `bloody.Unavailable`.

**Success status.** The stated one. Else `204` when it returns nothing, `201` for `post_` and
`200` for the rest. A handler that returns nothing answers `204` or `202`; one that returns a
value cannot answer `204`.

**Order of checks.** Method and path, then access, then the inputs, then, for a `Once` handler,
the key, then the handler.

### Inputs

| Parameter | Read from | Types |
|---|---|---|
| named as a `{value}` of the path | the path | `str`, `u64`, a refined `u64` |
| marked `@bloody.Route(header: "X-Source")` | that request header | `str`, or `Option<str>` when it may be left out |
| a struct with [`Query`](#query), on `GET` and `DELETE` | the query | see below |
| a struct with `std.Json`, on `POST`, `PUT` and `PATCH` | the body | any JSON type; at most one |

A path value is percent-decoded once, and `+` stays `+`. Text that is not UTF-8 answers `422`;
Blood's server refuses a malformed escape, such as `%zz`, with a plain `400`. A path with `%2F`,
or a segment that decodes to `.`, `..` or a control character, matches no route. A `u64` in a path or
query stops at [`MAX_ID`](#max_id-and-id).

## `CurrentUser` and `Public`

```rust
pub struct CurrentUser { /* private */ }
pub fn CurrentUser.id(u: CurrentUser) -> u64
pub struct Public {}
```

A `CurrentUser` parameter requires `Authorization: Bearer <token>`, which
[`Sessions`](#sessions) looks up. Only `bloody` can make one. A `Public` parameter states that
anyone may call the handler. Name it `_access`.

## `Sessions`

```rust
pub service Sessions {
    fn user_of(token: str) -> Option<u64> fails { Unavailable }
}
```

Who holds a token. `.None` answers `401`; `Unavailable` answers `500`. The app must provide it
when a handler takes `CurrentUser`. See [`SqlSessions`](auth.md#sqlsessions) and
[your own sessions](../how-to/sessions.md).

## `Api`

```rust
pub service Api {
    fn routes(mut call: Call)
}
```

An app: its routes, in one list. Write a layer for it that calls each `Route_for_<name>(mut call)`
once. The same list serves requests and builds the API document.

`Call` is one pass over that list. It has no public fields.

## `App`

```rust
pub layer App(title: str, version: str): http.App needs { Api, std.sys.Stdio }
```

Turns the provided `Api` into an `http.App`, and adds `GET /openapi.json` and `GET /docs`.
Both are built once, when the app starts.
Server failures are written to standard error. Two handlers with the same method and path, or
one on `/docs`, stop the server at start:

```text
tutorial: RouteConflict.Duplicate { method: Method.Get, first: 4, second: 21, path: /docs }
```

## `OWN_ROUTES`

```rust
pub const OWN_ROUTES: u32 = 3000000
```

The first route id for routes that you add in a [layer over `App`](../how-to/http-routes.md).

## `serve`

```rust
pub fn serve(name: str) -> u8
    needs { http.App, std.sys.Env, std.sys.Net, std.sys.Poll, std.sys.Clock, std.sys.Signals, std.sys.Stdio, std.tasks.Tasks }
```

Serves the provided `http.App` until `SIGTERM` or Ctrl-C, and returns the program's exit code.
It reads `PORT`, `HOST` and `WORKERS`; `name` starts its messages. Provide
`std.tasks.PoolTasks` in `main`. The [workers](../how-to/settings.md#workers) run at the same
time, so what the app's layers hold must be safe to share between threads; the compiler checks
it. See [settings](../how-to/settings.md).

## `AccessLog`

```rust
pub layer AccessLog: http.App needs { http.App, std.sys.Clock, std.sys.Stdio }
```

Writes a line to standard error for each request. Provide it inside `App`. See
[logs](../how-to/settings.md#logs).

## `Cors`

```rust
pub layer Cors(origins: str): http.App needs { http.App }
```

Lets web pages from `origins`, separated by commas, call the app. It allows the request headers
`Authorization`, `Content-Type` and `Idempotency-Key`. Provide it inside `App`. See
[CORS](../how-to/cors.md).

## `Error`

```rust
pub trait Error { fn table() -> str }
```

`@derive(bloody.Error)` goes on an enum. Each variant states `@bloody.Error(status: N)`, with N
from 400 to 599.

| Part of the answer | Comes from |
|---|---|
| `status` | the attribute |
| `title` | the standard text for the status |
| `code` | the variant's name: `OutOfStock` becomes `out_of_stock` |
| `detail` | the variant's doc comment, else the code with spaces |

Values inside a variant are not sent. `table()` gives one `status<TAB>code<TAB>detail` line for
each variant.

## `Problem` and `problem`

```rust
pub struct Problem {
    pub title: str,
    pub status: u16,
    pub code: str,
    pub detail: str,
    pub field: Option<str> = .None,
}
pub fn problem(status: u16, code: str, detail: str, field: Option<str> = .None) -> http.Response
```

The body of every error answer (`application/problem+json`, RFC 9457). Use `problem` in your own
[layers](../how-to/http-routes.md) to answer in the same shape. `field` names the input at fault
and is left out when there is none.

## `Unavailable`

```rust
pub struct Unavailable { pub reason: str }
```

The server could not do its work. The client reads a plain `500`; `reason` goes to the log.

## `Query`

```rust
pub trait Query { fn from_query(query: str) -> Self fails { BadInput } }
```

`@derive(bloody.Query)` reads a struct from a query string.

| Field type | Accepts | When left out |
|---|---|---|
| `str` | percent-encoded UTF-8 | `422`, unless it has a default |
| `u64` | a whole number up to `MAX_ID` | `422`, unless it has a default |
| `i64` | a whole number, negative or not | `422`, unless it has a default |
| `bool` | `true` or `false` | `422`, unless it has a default |
| refined `str` or `u64` | a value that fits the rule | `422`, unless it has a default |
| an enum of plain names with `std.Json` | a name as `std.Json` writes it | `422` |
| `Option` of any of these | as above | `.None` |
| `Vec` of any of these | the key repeated: `?tag=a&tag=b` | empty |

A default is a literal, such as `= 20`; a `str` with a rule, an enum and a `Vec` take none. Unknown parameters
are ignored. When a key with one value comes twice, the first counts. You can call
`bloody.Query.from_query<T>(text)` yourself.

## `BadInput`

```rust
pub struct BadInput { pub field: str, pub expected: str, pub found: str }
```

A value that does not fit its type. It answers `422 bad_input`.

## `Page` and `Items`

```rust
pub type PageSize = u64 where 1 <= self && self <= 100

pub struct Page { pub size: PageSize = 20, pub after: u64 = 0 }
pub fn Page.limit(p: Page) -> u64

pub struct Items<T> { pub items: Vec<T>, pub next: Option<u64> }
pub fn Items.of<T>(move rows: Vec<T>, page: Page, id: |T| -> u64) -> Items<T>
```

`Page` is a query struct: `?size=20&after=0`. `limit()` is `size + 1`. `Items.of` takes rows read
in id order with that limit, keeps `size` of them, and sets `next` to the last kept id when
there is more. See [pages](../tutorial/pages.md).

## `MAX_ID` and `Id`

```rust
pub const MAX_ID: u64 = 9223372036854775807
pub type Id = u64 where self <= 9223372036854775807
```

The largest whole number a database stores as an id. Path and query numbers are limited to it.
Use `Id` for an id in a body.

## `Once`

```rust
pub struct Once { /* private */ }
```

A parameter of this type makes a handler run once for each `Idempotency-Key`. It needs
`CurrentUser`, and `post_`, `put_`, `patch_` or `delete_`. The app must provide
[`Replies`](#replies) and open a transaction with [`bloody.once.transact`](once.md#transact).

## `Replies`

```rust
pub struct Kept { pub request: str, pub status: u16, pub body: str }

pub service Replies {
    fn find(user: u64, key: str) -> Option<Kept> fails { Unavailable }
    fn keep(user: u64, key: str, reply: Kept) fails { Unavailable }
}
```

Keeps answers by user and key. `request` names the method, path, query and a hash of the body.
[`SqlReplies`](once.md#sqlreplies) is the layer that ships.

## Opening a transaction yourself

These four functions are for a package that stores answers in its own way, as `bloody.once`
does.

| Function | Does |
|---|---|
| `awaits_transaction(call: Call) -> bool` | whether the matched handler takes `Once` and waits |
| `enter_transaction(mut call: Call)` | starts the second visit, inside the transaction |
| `refused(call: Call) -> bool` | whether the answer is an error, so the work must be undone |
| `abandon(mut call: Call, reason: str)` | answers `500` because the transaction failed |

## The API document

```rust
pub struct Endpoint { pub method: str, pub path: str, pub operation: str, pub schemas: str }
pub fn endpoints() -> Vec<Endpoint> needs { Api }
pub fn openapi(title: str, version: str) -> str needs { Api }
```

`endpoints` lists the app's endpoints in order; `operation` is the OpenAPI operation object as
JSON, and `schemas` the named types it refers to, one `name<TAB>schema` line each. `openapi` is
the whole document, the same text that `/openapi.json` serves.

## Used by generated code

The derives write calls to these public items. You do not call them in a normal app.

| Item | Does |
|---|---|
| `derive_route(s: std.meta.Schema)` | the `Route` derive |
| `derive_error(s: std.meta.Schema)`, `ErrorAttrs { status: u16 }` | the `Error` derive and its attribute |
| `derive_query(s: std.meta.Schema)` | the `Query` derive |
| `listing(call)`, `list(mut call, ...)` | record an endpoint |
| `turn(mut call)`, `answer(mut call, reply)` | run the matched route and keep its answer |
| `anyone()`, `current_user(mut call)` | make `Public` and `CurrentUser` |
| `body_of<T>(call)`, `query_of<T>(call)` | read a body or a query |
| `path_text(call, slot, name)`, `path_number(call, slot, name)` | read and decode a path value |
| `header_text(call, name)`, `header_option(call, name)` | read a request header |
| `path_refined(name, expected, found)` | refuse a path value that breaks its rule |
| `query_text`, `query_all`, `query_has` | a key's first value, all its values, its presence |
| `parse_number`, `parse_signed`, `parse_bool`, `parse_enum` | read one query value |
| `bad_number(name, expected, found)`, `bad_text(name, expected, found)` | refuse a query value that breaks its rule |
| `bad_input(field, expected, found)` | the `422` answer |
| `ok(value)`, `created(value)`, `no_content()` | the success answers |
| `error_table<E>()`, `error_at<E>(index)` | an error enum's rows and answers |
| `unavailable(mut call, reason)`, `failed<E>(mut call, error)` | the plain `500` |
| `begin_once(mut call, user)`, `answer_once(mut call, reply)` | claim a key and keep its answer |
