# Accounts and the current user

A handler that takes `user: bloody.CurrentUser` requires a session. Create `me.blood`:

```rust
--8<-- "examples/tutorial/me.blood"
```

`user.id()` is the id of the signed-in user. Only Bloody can make a `CurrentUser`, so a handler
cannot be given a made-up one. Add to `all_routes`:

```rust
--8<-- "examples/tutorial/main.blood:me-route"
```

Without a session the answer is `401`, before any input is checked:

```sh
curl -i http://127.0.0.1:8080/me
```

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer
Content-Type: application/problem+json

{"title":"Unauthorized","status":401,"code":"unauthenticated","detail":"sign in and send your session token"}
```

## Where sessions come from

Your project already has accounts. They come from `bloody.auth`, an optional package, in three
places of `main.blood`:

1. `bloody.auth.migration(1)` in `migrations` creates the tables.
2. `bloody.auth.routes(mut call)` in `all_routes` adds the endpoints.
3. `provide { bloody.auth.SqlSessions, ... }` tells Bloody where sessions are.

| Route | Does |
|---|---|
| `POST /users` | creates an account and signs in |
| `POST /sessions` | signs in |
| `DELETE /sessions` | signs out of every session |
| `PUT /password` | changes the password |

```sh
curl -i -X POST http://127.0.0.1:8080/users \
  -d '{"email":"ada@example.com","password":"correct horse"}'
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"token":"60467357bd1a86a5eb35aa28ac7ab22af1d372ed964e26c7a7821560753286a6","user":1,"expires_at":1800577230}
```

Put your token in a shell variable and use it:

```sh
TOKEN=<your token>
curl -i http://127.0.0.1:8080/me -H "Authorization: Bearer $TOKEN"
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"id":1}
```

Change the password with your token and the current password:

```sh
curl -i -X PUT http://127.0.0.1:8080/password -H "Authorization: Bearer $TOKEN" \
  -d '{"current_password":"correct horse","new_password":"battery staple"}'
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"token":"3c4d96d21575ef9432027dbfcf49e2d0d18c37c2944759b521ad2f35cbae9777","user":1,"expires_at":1800581013}
```

Every earlier session has ended, including the one in `$TOKEN`. Put the new token there.

A few answers you can meet:

```sh
curl -X POST http://127.0.0.1:8080/users -d '{"email":"Ada@Example.com","password":"another password"}'
curl -X POST http://127.0.0.1:8080/users -d '{"email":"ada","password":"correct horse"}'
curl -X POST http://127.0.0.1:8080/users -d '{"email":"bob@example.com","password":"short"}'
curl -X POST http://127.0.0.1:8080/sessions -d '{"email":"ada@example.com","password":"wrong password"}'
```

```json
{"title":"Conflict","status":409,"code":"email_taken","detail":"An account with this email exists."}
{"title":"Unprocessable Content","status":422,"code":"invalid_email","detail":"The email needs a name and a domain, such as ada@example.com."}
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"password: expected Password"}
{"title":"Unauthorized","status":401,"code":"wrong_credentials","detail":"The email or the password is wrong."}
```

## What to know

- Emails are trimmed and lowercased. Passwords are 8 to 256 bytes.
- Passwords are hashed with Argon2id. The database keeps only a hash of each token.
- A session lasts 30 days.
- After 10 password tries for one email, further tries answer `429` for up to 15 minutes. Someone who
  knows an email can use this to keep its owner out for that time.
- There is no password reset yet. A change needs the current password.

!!! warning
    `CurrentUser` proves who is calling, not what they own. Look records up by owner. The next
    page shows how.

The details are in the [`bloody.auth` reference](../reference/auth.md). To keep sessions
elsewhere, see [your own sessions](../how-to/sessions.md).

Next: [database](database.md).
