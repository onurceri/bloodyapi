# Plain routes and every answer

A Bloody app becomes an ordinary `http.App`. A layer around it can add routes that are not
Bloody handlers, or change every answer. `bloody.Cors` is such a layer.

## A plain route

```rust
--8<-- "examples/tutorial/extend.blood:route"
```

- `routes` first adds the app's routes, then its own.
- Route ids must not collide with Bloody's. Count from `bloody.OWN_ROUTES`.
- `handle` answers its own route, and passes every other request on.

A plain route has no access check, no input check and no place in the API document.

## Change every answer

```rust
--8<-- "examples/tutorial/extend.blood:header"
```

## Put them around the app

Provide them inside `bloody.App`. The last one provided sees the request first.

```rust
--8<-- "examples/tutorial/extend.blood:serve"
```

```sh
curl -i http://127.0.0.1:8080/robots.txt
```

```http
HTTP/1.1 200 OK
X-Content-Type-Options: nosniff
Content-Type: text/plain

User-agent: *
```

See the [Blood primer](blood-primer.md#services-and-layers) for how layers work.
