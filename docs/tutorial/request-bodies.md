# Request bodies and rules

On `POST`, `PUT` and `PATCH`, a handler reads a JSON body into a struct that derives
`std.Json`. Create `reviews.blood`:

```rust
--8<-- "examples/tutorial/reviews.blood:types"
```

`Title` and `Stars` are refined types: put a rule in a type, and it holds everywhere the type is
used. A `str` rule with `self.len()` counts **bytes**, not characters.

Now add what the handler answers and the handler itself:

```rust
--8<-- "examples/tutorial/reviews.blood:receipt"

--8<-- "examples/tutorial/reviews.blood:post"
```

A handler takes at most one body, and it can have any parameter name. Add to `all_routes`:

```rust
--8<-- "examples/tutorial/main.blood:body-route"
```

## Try it

```sh
curl -i -X POST http://127.0.0.1:8080/reviews \
  -d '{"title":"Dune","stars":5,"genre":"Fiction"}'
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"title":"Dune","stars":5,"genre":"Fiction","has_note":false}
```

`note` and `spoiler` were left out. An `Option` field or a field with a default may be; every
other field is required.

A body that does not fit is refused with the field's name, in `detail` and on its own in `field`:

```sh
curl -X POST http://127.0.0.1:8080/reviews -d '{"title":"Dune","stars":9,"genre":"Fiction"}'
curl -X POST http://127.0.0.1:8080/reviews -d '{"title":"","stars":5,"genre":"Fiction"}'
curl -X POST http://127.0.0.1:8080/reviews -d '{"title":"Dune","stars":5,"genre":"Poetry"}'
curl -X POST http://127.0.0.1:8080/reviews -d '{"stars":5,"genre":"Fiction"}'
curl -X POST http://127.0.0.1:8080/reviews -d '{"title":"Dune",'
```

```json
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"stars: expected Stars (1 <= self && self <= 5)","field":"stars"}
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"title: expected Title","field":"title"}
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"genre: expected Genre","field":"genre"}
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"title: expected Title","field":"title"}
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"body: expected str at byte 16"}
```

- A missing field gets the same answer as a wrong one.
- A rule on length, such as `self.len()`, is checked but its text is not shown: Blood 0.0.25
  does not pass it on. The answer names the type only.
- Fields that the struct does not have are ignored.
- `Content-Type` is not checked. The body is read as JSON.
- A body over 1 MiB is refused before it reaches Bloody, with a plain `413`.

!!! tip "Ids in a body"
    A `u64` in a body can be larger than a database stores. Use `bloody.Id` for an id. The
    [Once page](once.md) does.

Next: [answers](answers.md).
