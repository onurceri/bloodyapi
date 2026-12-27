# First endpoint

Create `hello.blood`:

```rust
--8<-- "examples/tutorial/hello.blood"
```

Three parts make this an endpoint.

**`@derive(bloody.Route)`** makes the function a handler.

**Its name is its method and path.**

| Function | Route | Success |
|---|---|---|
| `get_hello` | `GET /hello` | `200` |
| `get_orders_by_id` | `GET /orders/{id}` | `200` |
| `post_orders` | `POST /orders` | `201` |
| `delete_orders_by_id`, returning nothing | `DELETE /orders/{id}` | `204` |

A name starts with `get_`, `post_`, `put_`, `patch_` or `delete_`. Each following `_word` is a
path segment, and `_by_name` is a value in the path.

A path the name cannot say, such as `/order-items`, is
[written on the access parameter](path-parameters.md#a-path-the-name-cannot-say).

**It states who may call it.** `_access: bloody.Public` lets anyone call it.

The first line of the doc comment (`///`) is the endpoint's summary in the API document.

## List it

A handler that is in no list is not served. `bloody check` finds that:

```sh
bloody check
```

```text
check: ok: check
test: ok listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0
hello.blood:5: unlisted_route: `get_hello` is not served; add `Route_for_get_hello(mut call)` to the app's routes
not ok
```

Add the line to `all_routes` in `main.blood`, below `bloody.auth.routes(mut call)`:

```rust
--8<-- "examples/tutorial/main.blood:hello-route"
```

The derive wrote `Route_for_get_hello` for you.

## Add a test

Add this to `tutorial_tests.blood`:

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:first-test"
```

Then run `bloody check` and `blood run tutorial.main`, and ask:

```sh
curl -i http://127.0.0.1:8080/hello
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

"hello"
```

Every answer body is JSON, so a string comes in quotes.

Paths and methods that the app does not have are answered for you:

```sh
curl -i http://127.0.0.1:8080/nothing
curl -i -X POST http://127.0.0.1:8080/hello
```

```http
HTTP/1.1 404 Not Found
Content-Type: application/problem+json

{"title":"Not Found","status":404,"code":"not_found","detail":"no such endpoint"}
```

```http
HTTP/1.1 405 Method Not Allowed
Allow: GET, HEAD
Content-Type: application/problem+json

{"title":"Method Not Allowed","status":405,"code":"method_not_allowed","detail":"this path answers GET, HEAD"}
```

## Access is never assumed

Leave out `_access: bloody.Public` and the project does not compile:

```text
[expand] rejected derive_attr: get_report: `get_report` does not state who may call it. Add `user: bloody.CurrentUser` to require a session, or `_access: bloody.Public` to let anyone call it (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

All such messages are on the [refusals page](../reference/refusals.md).

The server does not reload. After a change, stop it with Ctrl-C and run it again.

Next: [path parameters](path-parameters.md).
