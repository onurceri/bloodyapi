# OpenAPI details

`GET /openapi.json` answers an OpenAPI 3.1.0 document, built from the app's routes on each
request. `GET /docs` shows it with Swagger UI 5.36.0, loaded from the jsDelivr CDN with
integrity hashes. Both are public and cannot be turned off.

## The document

| Field | Value |
|---|---|
| `info.title`, `info.version` | the arguments of `bloody.App` |
| `components.schemas.Problem` | the [error answer](errors.md) |
| `components.schemas.<name>` | each struct, enum and `Items<T>` that a route reads or answers |
| `components.securitySchemes.session` | HTTP `bearer` |

It has no `servers` field.

A named schema is listed once and referred to with `$ref`. Its name is the type's full name,
such as `shop.Order`, so two types called `Order` stay apart. `bloody.Items<shop.Order>` is
`Items_shop.Order`. Refined types and everything else are written in place.

## One operation

| Field | Value |
|---|---|
| `operationId` | the function's name |
| `tags` | the first path segment; `api` for `/api/v1/orders` |
| `summary` | the first line of the doc comment; empty without one |
| `description` | the rest of the doc comment; empty without one |
| `x-needs` | the services in `needs`, such as `["sql.Db"]` |
| `parameters` | path and query values, and the `Idempotency-Key` header |
| `requestBody` | the body struct |
| `security` | `session`, when the handler takes `CurrentUser` |
| `responses` | the success, and one entry for each error status |

Errors that share a status share one entry. Its `description` lists each `code` with its
`detail`.

## Types

| Blood | Schema |
|---|---|
| `str` | `{"type":"string"}` |
| `bool` | `{"type":"boolean"}` |
| `u8` to `u64` | `{"type":"integer","minimum":0}` |
| signed integers | `{"type":"integer"}` |
| `f32`, `f64` | `{"type":"number"}` |
| `u64` in a path or query | with `"maximum": 9223372036854775807` |
| `Option<T>` in a body or answer | `anyOf` with `null` |
| `Vec<T>` | `array` |
| `bloody.Items<T>` | an object with `items` and `next` |
| a struct | `object`; `required` holds the fields with no default that are not `Option` |
| an enum of plain names | `string` with `enum` |

## Rules

A rule on a number becomes `minimum`, `maximum`, `exclusiveMinimum` or `exclusiveMaximum`, from
each part joined with `&&`. On a `str`, `self != ""` becomes `minLength: 1`.

`x-rule` holds the whole rule as written, such as `"1 <= self && self <= 1000"`. A rule with
`||` gives no bounds, only `x-rule`.

```json
{"type":"integer","minimum":1,"maximum":1000,"x-rule":"1 <= self && self <= 1000"}
```

## What the document does not show

- Rules on length, such as `self.len() <= 100`: Blood 0.0.25 does not pass their text on.
- A name changed with `@std.Json(rename: ...)`; the field's own name is shown.
- Doc comments on fields and types.
- `404`, `405` and the [answers from Blood's server](errors.md#before-bloody).
- Response headers, such as `Idempotency-Replayed`.
- [Plain routes](../how-to/http-routes.md) added outside Bloody.

## x- fields

| Field | Where | Holds |
|---|---|---|
| `x-needs` | operation | the services the handler uses |
| `x-rule` | schema | the type's rule, as Blood code |
