# Reference

Facts, one page per subject. Signatures are as in the source of version 0.4.3.

- Packages: [`bloody`](bloody.md), [`bloody.auth`](auth.md), [`bloody.once`](once.md),
  [`bloody.jobs`](jobs.md) (not in a release yet)
- [Errors and status codes](errors.md) that the framework answers
- [Compile-time refusals](refusals.md) and how to fix them
- [The `bloody` command](cli.md): `new`, `check`, rules, exit codes, JSON
- [OpenAPI details](openapi.md)

| I want to | Look at |
|---|---|
| name a route | [`Route`](bloody.md#route) |
| read a path, query or body value | [Inputs](bloody.md#inputs) |
| require a session | [`CurrentUser`](bloody.md#currentuser-and-public) |
| declare an error | [`Error`](bloody.md#error) |
| return a list in pages | [`Page` and `Items`](bloody.md#page-and-items) |
| make a request safe to repeat | [`Once`](bloody.md#once) |
| set the port or host | [`serve`](bloody.md#serve) |
| allow a web origin | [`Cors`](bloody.md#cors) |
