# Working on starter

An API built with [Bloody](https://github.com/onurceri/bloodyapi). Its documentation is at
<https://onurceri.github.io/bloodyapi/>. `notes.blood` shows the shape of a feature.

## Add an endpoint

1. Write the input and output structs. Put limits in refined types, not in the handler.
2. Add each failure to the feature's error enum with its `@bloody.Error(status: ...)`.
3. Write the handler with `@derive(bloody.Route)`. Its name is its route: `get_notes_by_id` is
   `GET /notes/{id}`. State its access with `user: bloody.CurrentUser` or `_access: bloody.Public`.
4. Take `_once: bloody.Once` in a `post_` handler. Return lists as `bloody.Items`.
5. Put the owner in every query, and answer `404` for someone else's row.
6. Add `Route_for_<name>(mut call)` to `Routes` in `main.blood`.
7. Test success, no session, bad input and another user's row.

## Check your work

Run `bloody check` after each change. It type-checks, runs the tests and finds routes that are
not served, repeatable or tied to their user. Its messages say what to write. Do not weaken a
type or a test to get past one.
