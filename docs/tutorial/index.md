# Tutorial

This tutorial builds a small API for a library: a catalog of books, a reading list for each
user, a reading log, and staff picks. Read the pages in order. Each one adds to the project of
the page before.

You need Blood 0.0.19 and the `bloody` command; see [Install](../index.md#install). If Blood is
new to you, keep the [Blood primer](../how-to/blood-primer.md) open.

## How to read the examples

- The Blood code comes from
  [`examples/tutorial`](https://github.com/onurceri/bloodyapi/tree/main/examples/tutorial),
  which is compiled and tested with every change to Bloody.
- Requests use `curl`. The server listens on <http://127.0.0.1:8080>.
- Answers show the status line, the headers that matter and the body. `Date` and
  `Content-Length` are left out.

## Pages

1. [First project](first-project.md)
2. [First endpoint](first-endpoint.md)
3. [Path parameters](path-parameters.md)
4. [Query parameters](query-parameters.md)
5. [Request bodies and rules](request-bodies.md)
6. [Answers](answers.md)
7. [Errors](errors.md)
8. [Accounts and the current user](accounts.md)
9. [Database and migrations](database.md)
10. [Pages of results](pages.md)
11. [Safe retries with Once](once.md)
12. [Roles and ownership](roles.md)
13. [Testing](testing.md)
14. [OpenAPI and /docs](openapi.md)
