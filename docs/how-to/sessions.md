# Your own sessions

Bloody asks one service who holds a token:

```rust
pub service Sessions {
    fn user_of(token: str) -> Option<u64> fails { Unavailable }
}
```

The token is what comes after `Authorization: Bearer`. Answer the user's id, or `.None` for
`401`. Fail with `bloody.Unavailable` when you cannot tell, for example because another service
is down: the client reads `500`, and your reason is logged.

`bloody.auth.SqlSessions` is one layer for this service. Write another, and leave `bloody.auth`
out.

## The smallest one

```rust
--8<-- "examples/shop/extend_tests.blood:sessions"
```

It accepts one fixed token. It is for tests.

## JWT

This layer accepts a token that another system signed with HS256. It uses Blood's `jwt`
package.

!!! warning
    Blood's `jwt` package is early pre-alpha and unaudited. Do not use it in production.

Add the package to `package.blood`, in `deps`, then run `blood pkg lock`:

```text
Dep { name: "jwt", source: .Blood }
```

Create `own_sessions.blood`:

```rust
namespace tutorial

--8<-- "examples/tutorial/own_sessions.blood:jwt"

--8<-- "examples/tutorial/own_sessions.blood:wire"
```

Then replace `main` in `main.blood`:

```rust
pub fn main() -> u8 needs { std.sys.Env, std.sys.Net, std.sys.Poll, std.sys.Clock, std.sys.Signals, std.sys.Stdio } {
    provide { std.tasks.PoolTasks } { serve_with_jwt() }
}
```

`TokenRoutes` lists the routes that this app serves, here only `get_me`. To use JWT for a whole
app, remove `bloody.auth.routes(mut call)` and `bloody.auth.SqlSessions` from its list and add
`bloody.Sessions` to the `needs` of the list and of its layer.

## Try it

`token.sh` signs a test token for user 7 with `openssl`:

```sh
b64() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }
header=$(printf '{"alg":"HS256","typ":"JWT"}' | b64)
claims=$(printf '{"sub":"7","exp":%s}' "$(($(date +%s) + 3600))" | b64)
signature=$(printf '%s.%s' "$header" "$claims" | openssl dgst -sha256 -hmac "$JWT_SECRET" -binary | b64)
echo "$header.$claims.$signature"
```

```sh
export JWT_SECRET='a secret of at least thirty-two bytes'
blood run tutorial.main
```

In a second terminal, with the same `JWT_SECRET`:

```sh
TOKEN=$(sh token.sh)
curl -i http://127.0.0.1:8080/me -H "Authorization: Bearer $TOKEN"
curl -i http://127.0.0.1:8080/me -H "Authorization: Bearer ${TOKEN}x"
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"id":7}
```

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer
Content-Type: application/problem+json

{"title":"Unauthorized","status":401,"code":"unauthenticated","detail":"sign in and send your session token"}
```

The server logs why it refused:

```text
tutorial: refused a token: Error.InvalidSignature
```

With a secret shorter than 32 bytes, every signed-in request answers `500`:

```text
bloody: /me: Error.InvalidKeyLength { expected_min: 32, actual: 5 }
```

## What to know

- The layer checks the signature and `exp`. It does not check `iss` or `aud`. Add them to
  `jwt.Validation` if your issuer sets them.
- A signed token cannot be taken back before it expires.
- `get_me` trusts the id in `sub`. There need not be a row in your `users` table for it.
