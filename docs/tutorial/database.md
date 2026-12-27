# Database and migrations

Your project uses SQLite through Blood's `sql` package. A handler that reads or writes says
`needs { sql.Db }`. To use PostgreSQL instead, see [Postgres](../how-to/postgres.md).

Now each user gets a reading list. Create `entries.blood` with its types:

```rust
--8<-- "examples/tutorial/entries.blood:types"
```

`sql.Row` lets a query return an `Entry`.

## A migration

A migration is one numbered step that changes the database. Add it to the end of `migrations`
in `main.blood`:

```rust
--8<-- "examples/tutorial/main.blood:entries-migration"
```

The app runs new migrations when it starts. Never change one that has run.

!!! note "`MigrationMismatch`"
    If `app.db` still has the starter's migration 3, the app stops with:

    ```text
    tutorial: Error.MigrationMismatch { version: 3 }
    ```

    Delete `app.db`, as the [first page](first-project.md#clear-the-example) says.

## Write

Add to `entries.blood`:

```rust
--8<-- "examples/tutorial/entries.blood:put"
```

`sql"... ${value}"` sends `value` as a parameter. It never becomes SQL text, so it cannot inject
SQL.

`PUT` here means "make the entry be this", so sending it twice does no harm.

## Read and delete, by owner

```rust
--8<-- "examples/tutorial/entries.blood:get"
```

Every query names the owner: `AND user_id = ${user.id()}`. For another user's entry the answer
is `404`, the same as for no entry, so nobody learns what others have.

List the three handlers:

```rust
--8<-- "examples/tutorial/main.blood:entry-routes"
```

## Try it

Start the app again. Sign up, or sign in if you have an account, and set `TOKEN`.

```sh
curl -i -X PUT http://127.0.0.1:8080/entries/1 \
  -H "Authorization: Bearer $TOKEN" -d '{"note":"for June"}'
curl -i http://127.0.0.1:8080/entries/1 -H "Authorization: Bearer $TOKEN"
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"book":1,"note":"for June"}
```

Both requests answer this. Add a second book, then delete it:

```sh
curl -X PUT http://127.0.0.1:8080/entries/2 \
  -H "Authorization: Bearer $TOKEN" -d '{"note":"a gift"}'
curl -i -X DELETE http://127.0.0.1:8080/entries/2 -H "Authorization: Bearer $TOKEN"
```

```http
HTTP/1.1 204 No Content
```

A second user who asks for your entry reads:

```http
HTTP/1.1 404 Not Found
Content-Type: application/problem+json

{"title":"Not Found","status":404,"code":"not_listed","detail":"This book is not on your list."}
```

Put book 2 back with the `PUT` above; the next page needs two entries.

Next: [pages of results](pages.md).
