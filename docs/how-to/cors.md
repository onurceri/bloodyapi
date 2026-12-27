# CORS

A browser does not let a web page on one origin read answers from another, unless the server
allows it. Without `bloody.Cors`, only pages of the app's own origin get in.

Provide `bloody.Cors` with the origins, separated by commas, **inside** `bloody.App`:

```rust
provide { bloody.App("Shop", "0.1.0") } {
    provide { bloody.Cors("https://shop.example"), std.tasks.PoolTasks } { bloody.serve("shop") }
}
```

The tutorial's app does it together with [two more layers](http-routes.md):

```rust
--8<-- "examples/tutorial/extend.blood:serve"
```

In `main`, put `provide { std.tasks.PoolTasks } { serve_for_web() }` in place of the lines with
`bloody.App` and `bloody.serve`.

## What it answers

A browser first asks with `OPTIONS`:

```sh
curl -i -X OPTIONS http://127.0.0.1:8080/entries/1 \
  -H 'Origin: https://app.example' -H 'Access-Control-Request-Method: PUT'
```

```http
HTTP/1.1 204 No Content
Vary: Origin
Access-Control-Allow-Origin: https://app.example
Access-Control-Allow-Methods: GET, POST, PUT, PATCH, DELETE, OPTIONS
Access-Control-Allow-Headers: Authorization, Content-Type, Idempotency-Key
Access-Control-Max-Age: 600
X-Content-Type-Options: nosniff
Content-Type: text/plain; charset=utf-8
```

Refusals carry the header too, so the page can read them:

```sh
curl -i http://127.0.0.1:8080/me -H 'Origin: https://app.example'
```

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer
Vary: Origin
Access-Control-Allow-Origin: https://app.example
X-Content-Type-Options: nosniff
Content-Type: application/problem+json

{"title":"Unauthorized","status":401,"code":"unauthenticated","detail":"sign in and send your session token"}
```

For another origin, `Access-Control-Allow-Origin` is left out, and the browser blocks the page.

The allowed request headers are fixed: `Authorization`, `Content-Type` and `Idempotency-Key`.
A page cannot read `Idempotency-Replayed`. CORS is not access control: it does not stop a
program such as `curl`.
