# OpenAPI and /docs

Every Bloody app serves two more routes:

| Route | Holds |
|---|---|
| `GET /openapi.json` | the API as an OpenAPI 3.1 document |
| `GET /docs` | [Swagger UI](https://swagger.io/tools/swagger-ui/) over that document |

Both are public. You wrote no schema: the document comes from the signatures that serve the
requests.

Open <http://127.0.0.1:8080/docs>. To try a signed-in endpoint, press **Authorize** and paste a
session token.

`/docs` loads Swagger UI from the jsDelivr CDN, so the browser needs internet access.

## From code to document

For `post_logs`, the document says among other things:

```json
"post": {
  "operationId": "post_logs",
  "tags": ["logs"],
  "summary": "Record pages you read",
  "description": "",
  "x-needs": ["sql.Db"]
}
```

and, in `components.schemas`, for the body's `pages` field:

```json
"pages": {"type": "integer", "minimum": 1, "maximum": 1000, "x-rule": "1 <= self && self <= 1000"}
```

| In your code | In the document |
|---|---|
| the function's name | `operationId`, the method and, unless stated, the path |
| the first path segment | the tag that groups endpoints |
| the doc comment | `summary` (first line) and `description` (the rest) |
| `needs` | `x-needs` |
| `CurrentUser` | the `session` bearer security, and a `401` |
| `Once` | the `Idempotency-Key` header, and `key_reused` |
| parameters and types | parameters, request body and schemas; structs and enums by name |
| `fails` | one answer for each status |

Check the document in a test as well:

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:openapi-test"
```

Everything the document can and cannot say is in the [OpenAPI reference](../reference/openapi.md).

## You are done

You have typed endpoints, checked input, named errors, accounts, a database with migrations,
pages, safe retries, a role check and tests. Next, see how to
[configure](../how-to/settings.md) and [deploy](../how-to/deploying.md) it.
