# Roles and ownership

Bloody has no role system. A check is a function, and the type system makes sure that it ran:
let it return a type that nothing else makes, and ask for that type where the check matters.

Create `picks.blood`:

```rust
--8<-- "examples/tutorial/picks.blood:check"
```

`priv id` means that only code in the same *namespace* can build a `Librarian`. Your project is
one namespace, so it is a rule for you to keep: write `Librarian { ... }` only in
`require_librarian`. To have the compiler enforce it, put the type and its function in another
namespace, such as `namespace tutorial.access`. Bloody does this for `CurrentUser`.

```rust
--8<-- "examples/tutorial/picks.blood:use"
```

`save_pick` asks for a `Librarian`. A handler that forgets `require_librarian` has none to give:

```text
[check] rejected type_mismatch: expected `tutorial.Librarian`, found `bloody.CurrentUser` (tutorial.put_picks_by_book) at picks.blood:39:15 (expr 6)
  --> picks.blood:39:15
   |
39 |     save_pick(user, book, input.why)?
error: 1 definition(s) refused
```

The `403` is in the API document, because `AccessError` is in the handler's `fails`. The same
shape covers tenants and records with an owner.

Add the tables and the route:

```rust
--8<-- "examples/tutorial/main.blood:picks-migration"
```

```rust
--8<-- "examples/tutorial/main.blood:pick-route"
```

## Try it

```sh
curl -i -X PUT http://127.0.0.1:8080/picks/1 \
  -H "Authorization: Bearer $TOKEN" -d '{"why":"sand"}'
```

```http
HTTP/1.1 403 Forbidden
Content-Type: application/problem+json

{"title":"Forbidden","status":403,"code":"not_librarian","detail":"Only a librarian may do this."}
```

There is no endpoint that makes a librarian; do it in the database, for example with the
`sqlite3` command. For user 1:

```sh
sqlite3 app.db 'INSERT INTO librarians(user_id) VALUES(1)'
```

The same request now answers:

```http
HTTP/1.1 204 No Content
```

Next: [testing](testing.md).
