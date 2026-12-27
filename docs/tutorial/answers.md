# Answers

A handler returns a value, and Bloody sends it as JSON. The return type is also the answer's
shape in the API document.

| Return type | Body |
|---|---|
| `str`, `bool`, numbers | a JSON value |
| a struct with `@derive(std.Json)` | an object |
| `Vec<T>` | an array |
| `Option<T>` | the value, or `null` |
| an enum of plain names, with `@derive(std.Json)` | the name as a string |
| `bloody.Items<T>` | one [page of results](pages.md) |
| nothing | no body, status `204` |

The status follows from the method and the return type.

| Handler | Status |
|---|---|
| returns nothing | `204` |
| `post_` that returns a value | `201` |
| any other that returns a value | `200` |

To answer with another, such as `202`, write it on the access parameter:
`@bloody.Route(status: 202) user: bloody.CurrentUser`. For a failure, see [errors](errors.md).

## A list

The `post_reviews` of the last page returns a struct. A list is as direct. Add to
`reviews.blood`:

```rust
--8<-- "examples/tutorial/reviews.blood:list"
```

And to `all_routes`:

```rust
--8<-- "examples/tutorial/main.blood:answer-route"
```

```sh
curl -i http://127.0.0.1:8080/genres
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

["Fiction","History","Science"]
```

An enum variant is written as its name. An enum whose variants carry values cannot be an answer,
because the API document cannot describe it.

For a list that grows without end, use [pages](pages.md) and not a `Vec`.

Next: [errors](errors.md).
