# Errors and status codes

Error answers from Bloody have the content type `application/problem+json`:

```json
{"title":"Not Found","status":404,"code":"not_found","detail":"no such endpoint"}
```

When one input is at fault, the answer also has `field`: the name of the body field, the query
key or the path value, or `Idempotency-Key`. Otherwise the member is left out.

```json
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"q: expected a value, found nothing","field":"q"}
```

## From `bloody`

| Status | `code` | `detail` | When |
|---|---|---|---|
| 401 | `unauthenticated` | `sign in and send your session token` | no valid session; the answer has `WWW-Authenticate: Bearer` |
| 404 | `not_found` | `no such endpoint` | no route has this path |
| 405 | `method_not_allowed` | `this path answers GET, HEAD` | the path exists with other methods; see `Allow` |
| 422 | `bad_input` | see below | an input does not fit its type |
| 422 | `key_reused` | `this key was used for a different request` | [`Once`](once.md) |
| 500 | `internal` | `the server could not answer; try again later` | the server failed; the reason is in the log |

A `GET` route also answers `HEAD`.

### The texts of `bad_input`

| Input | `detail` |
|---|---|
| a body field | `name: expected Type`, with the rule when Blood gives its text |
| a body that is not the JSON expected | `body: expected a JSON value at byte 0` |
| a path or query value | `size: expected PageSize (1 <= self && self <= 100), found 500` |
| an enum in the query | ``sort: expected one of `newest`, `oldest`, found new`` |
| a path or query value that is not UTF-8 | `name: expected percent-encoded UTF-8, found malformed text` |
| a missing header | `X-Source: expected a header, found nothing` |
| a missing query value | `q: expected a value, found nothing` |
| a `Once` key | `Idempotency-Key: expected a header of 1 to 255 bytes, new for each request you mean to make` |

Only the first bad value is reported.

### Causes of `500`

The log line is `bloody: <path pattern>: <reason>` on standard error.

- the handler failed with `sql.Error` or `bloody.Unavailable`;
- `Sessions.user_of` failed;
- the keys of a `Once` handler could not be read or kept, or its transaction failed;
- the app's routes never call `bloody.once.transact`.

## From `bloody.auth`

| Status | `code` | `detail` |
|---|---|---|
| 401 | `wrong_credentials` | `The email or the password is wrong.` |
| 409 | `email_taken` | `An account with this email exists.` |
| 422 | `invalid_email` | `The email needs a name and a domain, such as ada@example.com.` |
| 429 | `too_many_attempts` | `Too many attempts for this email. Wait 15 minutes.` |

## Before Bloody

Blood's server refuses these before routing. They are plain text, without a `code`, and close
the connection.

| Status | When |
|---|---|
| 400 | the request is not valid HTTP, or has a malformed escape such as `%zz` |
| 413 | the body is over 1 MiB |
| 414 | the address is too long |
| 431 | the request headers are too large |

## No answer

A handler that divides by zero or overflows ends the process, and the client gets nothing. See
[limits](../about/limits.md).

## Success

| Status | When |
|---|---|
| 200 | a handler returns a value |
| 201 | a `post_` handler returns a value |
| 204 | a handler returns nothing; also a CORS preflight |
