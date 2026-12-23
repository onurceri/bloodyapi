# First project

## Make it

```sh
bloody new tutorial
cd tutorial
```

```text
Made tutorial. Next:
  cd tutorial
  bloody check
  blood run tutorial.main
```

The name must use lowercase letters, digits and `_`, and start with a letter. This tutorial
assumes the name `tutorial`, which is also the namespace in every file.

| File | Holds |
|---|---|
| `package.blood` | the project's dependencies; Bloody comes from a Git tag |
| `main.blood` | the list of routes, the migrations and `main` |
| `notes.blood` | an example feature: notes that belong to a user |
| `notes_tests.blood` | its tests |
| `AGENTS.md` | how to add an endpoint, for coding agents and people |

!!! tip "VS Code"
    [Bloodier](https://marketplace.visualstudio.com/items?itemName=bloodier.bloodier) adds highlighting, formatting and compiler errors as you type. It is
    optional.

## Check it and run it

```sh
bloody check
```

```text
check: ok: check
test: ok listed=0 picked=2 executed=2 passed=2 failed=0 skipped=0 refused=0
ok
```

```sh
blood run tutorial.main
```

The server prints its address and waits:

```text
tutorial: http://127.0.0.1:8080/docs
```

Open that page to see every endpoint. In a second terminal, make an account:

```sh
curl -i -X POST http://127.0.0.1:8080/users \
  -d '{"email":"ada@example.com","password":"correct horse"}'
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"token":"7e6092404aed763738d860d3149acf1b4fe4b79d82746c6e3b79970f03a9440e","user":1,"expires_at":1800576962}
```

Write a note with your own token in place of `<token>`:

```sh
curl -i -X POST http://127.0.0.1:8080/notes \
  -H 'Authorization: Bearer <token>' -H 'Idempotency-Key: first-note' \
  -d '{"text":"hello"}'
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"id":1,"text":"hello"}
```

You have a working API. Stop the server with Ctrl-C.

## Clear the example

The rest of the tutorial writes its own features, so remove the notes.

1. Delete `notes.blood` and `notes_tests.blood`.
2. In `main.blood`, delete the four `Route_for_..._notes...` lines.
3. In `main.blood`, delete the migration named `notes` from `migrations`.
4. Delete the database, `app.db`, and any `app.db-*` files.

The list of routes now begins and ends like this:

```rust
--8<-- "examples/tutorial/main.blood:routes-head"
    }
}
```

Below it, `Routes` stays as `bloody new` wrote it:

```rust
--8<-- "examples/tutorial/main.blood:layer"
```

`all_routes` is the one list of what the app serves. `Routes` visits it, and visits it a second
time inside a database transaction for handlers that need one. You will add one line to
`all_routes` for each new handler.

## Keep one test

`bloody check` runs your tests, and it fails when a project has none. Create
`tutorial_tests.blood` with two helpers and a first test:

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:helpers"

--8<-- "examples/tutorial/tutorial_tests.blood:signup-test"
```

The test calls the whole app in memory. The [testing page](testing.md) explains how.

```sh
bloody check
```

```text
check: ok: check
test: ok listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0
ok
```

Next: [your first endpoint](first-endpoint.md).
