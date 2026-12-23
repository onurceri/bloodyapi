# Working with Bloody

For agents that build an API with Bloody or change Bloody itself. Rules are in the
[documentation](https://onurceri.github.io/bloodyapi/), whose sources are in [docs](docs); copy the
shape of [examples/shop](examples/shop).

## Add an endpoint

1. Write the input and output structs. Put limits in refined types, not in the handler.
2. Add each failure to the feature's error enum with its `@bloody.Error(status: ...)`.
3. Write the handler with `@derive(bloody.Route)`. State its access. Take `_once: bloody.Once`
   when a repeat would charge, send or create twice. Return lists as `bloody.Items`.
4. Add `Route_for_<name>(mut call)` to the app's `routes`.
5. Test success, no session, bad input, and another user's record.

Put the owner in every query (`WHERE id = $id AND user_id = $user`) and answer `404` for someone else's, so ids do not leak.

Check a role with a function that returns a type nothing else makes, and take that type where the
check matters; see `examples/shop/stock.blood`.

## Check your work

```sh
bloody check
blood lint
```

In this repository, build the command first: `blood build bloody.cli.main -o .blood/bloody`.

The documentation takes its code from marked sections under `examples/`. After a change in
behaviour, change the pages in `docs/` too; [contributing](docs/about/contributing.md) says how to
build them.

Refusals say what to write. Do not weaken a type or a test to get past one.
Lint also reports advice about Blood's own packages; only fix `bloody`, `bloody.auth`, `bloody.once`, `bloody.jobs`, `bloody.cli`, `shop`, `jobs` and
`starter`.

## Change Bloody

| File | Holds |
|---|---|
| `bloody/route.blood` | the derive that turns a signature into a route |
| `bloody/call.blood` | what generated routes call: access, inputs, answers |
| `bloody/query.blood`, `bloody/error.blood` | the other two derives |
| `bloody/schema.blood`, `bloody/openapi.blood` | JSON Schema, the document, `/docs` |
| `bloody/app.blood`, `bloody/serve.blood` | the `http.App`, and running it |
| `bloody/once.blood`, `once/once.blood` | idempotency keys, and their SQL storage |
| `bloody/page.blood` | pages |
| `jobs/jobs.blood` | background jobs; their tests are in `examples/jobs` |
| `auth/auth.blood` | accounts and sessions |
| `cli/` | the `bloody` command |
| `examples/tutorial` | the code of the tutorial and how-to pages |
| `examples/starter` | what `bloody new` writes; run `blood run embed.main` after a change |

Bloody stays small. Add something only when most APIs need it and an ordinary Blood function
cannot do it. Prefer lifting a limit to adding a concept, and keep one way to do each job.

Use what Blood ships before writing your own. If a Blood release covers something here, delete
ours.
