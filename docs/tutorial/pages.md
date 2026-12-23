# Pages of results

Do not return a whole table. Take `page: bloody.Page` and return `bloody.Items<T>`. Add to
`entries.blood`:

```rust
--8<-- "examples/tutorial/entries.blood:list"
```

`bloody.Page` reads `?size=20&after=0`. Both may be left out; `size` is 1 to 100.

The query has three parts that work together:

- `book > ${page.after}` starts after the last one the client has seen.
- `ORDER BY book` uses the same column.
- `LIMIT ${page.limit()}` reads one row more than the page holds, to learn whether another page
  follows.

`bloody.Items.of` takes the rows, the page, and a function that gives a row's id.

The column must be a whole number above zero that is different for each row of the list. Rows
added or removed between two requests do not shift the pages.

List it:

```rust
--8<-- "examples/tutorial/main.blood:page-route"
```

## Try it

With two entries in the list:

```sh
curl 'http://127.0.0.1:8080/entries?size=1' -H "Authorization: Bearer $TOKEN"
curl 'http://127.0.0.1:8080/entries?size=1&after=1' -H "Authorization: Bearer $TOKEN"
```

```json
{"items":[{"book":1,"note":"for June"}],"next":1}
{"items":[{"book":2,"note":"a gift"}],"next":null}
```

Send `next` as the following `after`, until `next` is `null`.

```sh
curl 'http://127.0.0.1:8080/entries?size=500' -H "Authorization: Bearer $TOKEN"
```

```json
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"size: expected PageSize (1 <= self && self <= 100), found 500"}
```

To filter a list as well, take a [query struct](query-parameters.md) before the page. The
[shop example](https://github.com/onurceri/bloodyapi/blob/main/examples/shop/orders.blood)
does.

Next: [safe retries](once.md).
