# Compile-time refusals

What Bloody refuses to compile, with the message and the fix. Each example was compiled in the
tutorial's project, in a file `mistake.blood` that starts with `namespace tutorial`. The last
line of `blood check` counts the refused definitions. `bloody check` shows the same messages.

A message that starts `[expand] rejected derive_attr` comes from Bloody. The others come from
Blood itself.

## Route

### No access stated

```rust
@derive(bloody.Route)
pub fn get_report() -> u64 { 1 }
```

```text
[expand] rejected derive_attr: get_report: `get_report` does not state who may call it. Add `user: bloody.CurrentUser` to require a session, or `_access: bloody.Public` to let anyone call it (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** add `user: bloody.CurrentUser` or `_access: bloody.Public`.

### Access stated twice

```rust
@derive(bloody.Route)
pub fn get_report(user: bloody.CurrentUser, _access: bloody.Public) -> u64 { user.id() }
```

```text
[expand] rejected derive_attr: _access: `get_report` states its access twice; keep one of `CurrentUser` and `Public` (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** keep one of the two.

### Not a function

```rust
@derive(bloody.Route)
pub struct get_report { pub a: u64 }
```

```text
[expand] rejected derive_attr: `bloody.Route` goes on a handler function; `get_report` is not one (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** put `bloody.Route` on the handler function.

### No method in the name

```rust
@derive(bloody.Route)
pub fn list_reports(_access: bloody.Public) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: list_reports: `list_reports` must start with its method: `get_`, `post_`, `put_`, `patch_` or `delete_` (Route_for_list_reports) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.list_reports`
error: 1 definition(s) refused
```

**Fix:** start the name with `get_`, `post_`, `put_`, `patch_` or `delete_`.

### No path in the name

```rust
@derive(bloody.Route)
pub fn get(_access: bloody.Public) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: get: `get` needs a path after its method, such as `get_orders` (Route_for_get) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get`
error: 1 definition(s) refused
```

**Fix:** add at least one word after the method.

### A parameter that is not in the path

```rust
@derive(bloody.Route)
pub fn get_report(_access: bloody.Public, id: u64) -> u64 { id }
```

```text
[expand] rejected derive_attr: id: `id` is not in the path `/report`. Put query values in a struct that derives `bloody.Query`, and a body in a struct that derives `std.Json` (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** name the value in the function, such as `get_report_by_id`, or move it into a query or body struct.

### A path value without a parameter

```rust
@derive(bloody.Route)
pub fn get_reports_by_id(_access: bloody.Public) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: get_reports_by_id: `/reports/{id}` names a value that `get_reports_by_id` does not take; add a parameter with the same name (Route_for_get_reports_by_id) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_reports_by_id`
error: 1 definition(s) refused
```

**Fix:** add a parameter with the same name as the value.

### A path value of another type

```rust
@derive(bloody.Route)
pub fn get_reports_by_id(_access: bloody.Public, id: u32) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: id: a path value is `str`, `u64` or a refined `u64` so far (Route_for_get_reports_by_id) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_reports_by_id`
error: 1 definition(s) refused
```

**Fix:** use `str`, `u64` or a refined `u64`. A `str` with a rule is refused too.

### Two bodies

```rust
@derive(std.Json)
pub struct Part { pub a: u64 }

@derive(bloody.Route)
pub fn post_reports(_access: bloody.Public, head: Part, tail: Part) -> u64 { head.a + tail.a }
```

```text
[expand] rejected derive_attr: tail: `post_reports` takes two bodies; join them in one struct (Route_for_post_reports) (in mistake.blood:6:1)
  hint: from `@derive` on `tutorial.post_reports`
error: 1 definition(s) refused
```

**Fix:** join them in one struct.

### A body on `GET` or `DELETE`

```rust
@derive(std.Json)
pub struct Part { pub a: u64 }

@derive(bloody.Route)
pub fn get_report(_access: bloody.Public, part: Part) -> u64 { part.a }
```

```text
[check] rejected trait_impl: no impl of `bloody.Query` for `tutorial.Part` (tutorial.Route_for_get_report) at expression 22 (in mistake.blood:6:1)
  hint: write `impl bloody.Query for tutorial.Part { ... }`. run `blood show --expanded tutorial.get_report` to inspect the expanded definition
error: 1 definition(s) refused
```

**Fix:** on these methods a struct is the query: give it `@derive(bloody.Query)`, or use `post_`, `put_` or `patch_`.

### A stated path on another parameter

```rust
@derive(bloody.Route)
pub fn get_report(_access: bloody.Public, @bloody.Route(path: "/x") id: u64) -> u64 { id }
```

```text
[expand] rejected derive_attr: id: `path` and `status` go on the access parameter; move them to the `CurrentUser` or `Public` parameter (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** move them to the access parameter. Only `header` goes on another one.

### A path without a leading `/`

```rust
@derive(bloody.Route)
pub fn get_report(@bloody.Route(path: "reports") _access: bloody.Public) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: _access: `path: "reports"` must start with `/`, as in `/order-items` (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** start the path with `/`.

### A malformed path

```rust
@derive(bloody.Route)
pub fn get_report(@bloody.Route(path: "/reports/") _access: bloody.Public) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: _access: `/reports/` has an empty segment; write one name between each `/`, with none at the end (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** remove the extra `/`. A brace inside a segment, such as `r{id}`, is refused with `a value is a whole segment`, and other characters with ``write `...` with letters, digits and `-._~` ``.

### A path value used twice

```rust
@derive(bloody.Route)
pub fn get_report(@bloody.Route(path: "/a/{id}/b/{id}") _access: bloody.Public, id: u64) -> u64 { id }
```

```text
[expand] rejected derive_attr: _access: `/a/{id}/b/{id}` uses `{id}` twice; give each value its own name (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** give each value its own name and parameter.

### A status that is not a success

```rust
@derive(bloody.Route)
pub fn get_report(@bloody.Route(status: 302) _access: bloody.Public) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: _access: `status: 302` is not a success status; use 200 to 299, and fail with a `bloody.Error` for the rest (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** use 200 to 299.

### `204` with a value

```rust
@derive(bloody.Route)
pub fn get_report(@bloody.Route(status: 204) _access: bloody.Public) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: _access: `status: 204` sends no body, but `get_report` returns a value; return nothing, or use another status (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** return nothing, or choose another status.

### No value with another status

```rust
@derive(bloody.Route)
pub fn post_reports(@bloody.Route(status: 201) _access: bloody.Public) {}
```

```text
[expand] rejected derive_attr: _access: `post_reports` returns nothing, so its status is 204 or 202; return a value to answer 201 (Route_for_post_reports) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.post_reports`
error: 1 definition(s) refused
```

**Fix:** return a value, or use `202` or `204`.

## Once

### `Once` without a user

```rust
@derive(bloody.Route)
pub fn post_reports(_access: bloody.Public, _once: bloody.Once) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: post_reports: `post_reports` takes `bloody.Once` but no `bloody.CurrentUser`; keys belong to a user (Route_for_post_reports) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.post_reports`
error: 1 definition(s) refused
```

**Fix:** add `user: bloody.CurrentUser`.

### `Once` on a handler that only reads

```rust
@derive(bloody.Route)
pub fn get_report(_user: bloody.CurrentUser, _once: bloody.Once) -> u64 { 1 }
```

```text
[expand] rejected derive_attr: get_report: `get_report` only reads, so it needs no `bloody.Once` (Route_for_get_report) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** remove `bloody.Once`.

## Errors

### A variant without a status, or outside 400 to 599

```rust
@derive(Copy, bloody.Error)
pub enum Oops { Bad }
```

```text
[expand] rejected derive_attr: Bad: `Oops.Bad` needs its HTTP status, such as `@bloody.Error(status: 409)`; use 400 to 599 (Error_for_Oops) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.Oops`
error: 1 definition(s) refused
```

**Fix:** add `@bloody.Error(status: ...)` to each variant.

### `bloody.Error` on a struct

```rust
@derive(Copy, bloody.Error)
pub struct Oops {}
```

```text
[expand] rejected derive_attr: `bloody.Error` goes on an enum; `Oops` is not one (Error_for_Oops) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.Oops`
error: 1 definition(s) refused
```

**Fix:** use an enum.

### A handler fails with a struct

```rust
@derive(std.Json)
pub struct Oops {}

@derive(bloody.Route)
pub fn get_report(_access: bloody.Public) -> u64 fails { Oops } { 1 }
```

```text
[expand] rejected derive_attr: get_report: `Oops` must be an enum that derives `bloody.Error` (Route_for_get_report) (in mistake.blood:6:1)
  hint: from `@derive` on `tutorial.get_report`
error: 1 definition(s) refused
```

**Fix:** fail with an enum that derives `bloody.Error`.

### A handler fails with an enum that has no derive

```rust
@derive(Copy)
pub enum Oops { Bad }

@derive(bloody.Route)
pub fn get_report(_access: bloody.Public) -> u64 fails { Oops } { 1 }
```

```text
[check] rejected trait_impl: no impl of `bloody.Error` for `tutorial.Oops` (tutorial.Route_for_get_report) at expression 12 (in mistake.blood:6:1)
  hint: write `impl bloody.Error for tutorial.Oops { ... }`. run `blood show --expanded tutorial.get_report` to inspect the expanded definition
error: 1 definition(s) refused
```

**Fix:** add `@derive(bloody.Error)`.

## Query

### `bloody.Query` on an enum

```rust
@derive(Copy, bloody.Query)
pub enum Filter { All }
```

```text
[expand] rejected derive_attr: `bloody.Query` goes on a struct; `Filter` is not one (Query_for_Filter) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.Filter`
error: 1 definition(s) refused
```

**Fix:** use a struct.

### A field of another type

```rust
@derive(Copy, bloody.Query)
pub struct Filter { pub year: u32 }
```

```text
[expand] rejected derive_attr: year: `bloody.Query` reads `str`, `u64`, `i64`, `bool`, refined `str` and `u64`, enums of plain names, and `Option` or `Vec` of these (Query_for_Filter) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.Filter`
error: 1 definition(s) refused
```

**Fix:** use one of those [types](bloody.md#query).

### A rule on another base

```rust
pub type Code = u32 where self <= 9

@derive(bloody.Query)
pub struct Filter { pub code: Code }
```

```text
[expand] rejected derive_attr: code: `bloody.Query` reads refined `str` and `u64`; `code` has another base (Query_for_Filter) (in mistake.blood:5:1)
  hint: from `@derive` on `tutorial.Filter`
error: 1 definition(s) refused
```

**Fix:** use a refined `u64` or `str`, or check the value in the handler.

### An enum that carries values

```rust
@derive(std.Json)
pub enum Range { All, Since { year: u64 } }

@derive(bloody.Query)
pub struct Filter { pub range: Range }
```

```text
[expand] rejected derive_attr: range: `range` is an enum whose `Since` carries values; a query enum has plain names only (Query_for_Filter) (in mistake.blood:6:1)
  hint: from `@derive` on `tutorial.Filter`
error: 1 definition(s) refused
```

**Fix:** use an enum of plain names, and a second field for the value.

### A list with a default

```rust
@derive(bloody.Query)
pub struct Filter { pub tag: Vec<str> = [] }
```

```text
[expand] rejected derive_attr: tag: `tag` is empty when no value is given; leave out its default (Query_for_Filter) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.Filter`
error: 1 definition(s) refused
```

**Fix:** remove the default.

### A default that is not a literal

```rust
fn this_year() -> u64 { 2026 }

@derive(Copy, bloody.Query)
pub struct Filter { pub year: u64 = this_year() }
```

```text
[expand] rejected derive_attr: year: `year` needs a literal default, such as `= 20` (Query_for_Filter) (in mistake.blood:5:1)
  hint: from `@derive` on `tutorial.Filter`
error: 1 definition(s) refused
```

**Fix:** write the value itself.

## Answers and bodies

### A type without `std.Json`

```rust
pub struct Plain { pub a: u64 }

@derive(bloody.Route)
pub fn get_plain(_access: bloody.Public) -> Plain { Plain { a: 1 } }
```

```text
[check] rejected trait_impl: no impl of `std.Json` for `tutorial.Plain` (tutorial.Route_for_get_plain) at expression 20 (in mistake.blood:5:1)
  hint: add `@derive(std.Json)` on `tutorial.Plain`, or write `impl std.Json for tutorial.Plain { ... }`. run `blood show --expanded tutorial.get_plain` to inspect the expanded definition
error: 1 definition(s) refused
```

**Fix:** add `@derive(std.Json)`.

### A type with no JSON form

```rust
@derive(bloody.Route)
pub fn get_pair(_access: bloody.Public) -> (u64, u64) { (1, 2) }
```

```text
[expand] rejected derive_attr: this type has no JSON form (Route_for_get_pair) (in mistake.blood:3:1)
  hint: from `@derive` on `tutorial.get_pair`
error: 1 definition(s) refused
```

**Fix:** return a struct, a `Vec` or a plain value.

### An enum whose variants carry values

```rust
@derive(std.Json)
pub enum Shape { Dot, Line { length: u64 } }

@derive(bloody.Route)
pub fn get_shape(_access: bloody.Public) -> Shape { .Dot }
```

```text
[expand] rejected derive_attr: `tutorial.Shape.Line` carries values, which the document cannot describe yet; use a struct, or an enum of plain names (Route_for_get_shape) (in mistake.blood:6:1)
  hint: from `@derive` on `tutorial.get_shape`
error: 1 definition(s) refused
```

**Fix:** use a struct, or an enum of plain names.

### A type that contains itself, or nests deeper than 16 levels

```rust
@derive(std.Json)
pub struct Node { pub children: Vec<Node> }

@derive(bloody.Route)
pub fn get_tree(_access: bloody.Public) -> Node { Node { children: [] } }
```

```text
[expand] rejected derive_attr: a type nests deeper than 16 levels (Route_for_get_tree) (in mistake.blood:6:1)
  hint: from `@derive` on `tutorial.get_tree`
error: 1 definition(s) refused
```

**Fix:** return a flat shape, such as a list with parent ids.

## Wiring

These come from Blood's type and service checks, in the tutorial's app.

### No session layer

```text
[check] rejected service_wiring: this call needs `bloody.Sessions`, which the enclosing definition does not hold — write `needs { bloody.Sessions }` on it, or provide it at the root (tutorial.all_routes) at main.blood:6:9 (expr 3)
 --> main.blood:6:9
  |
6 |         bloody.auth.routes(mut call)
  hint: add `needs { bloody.Sessions }` after the return type (`fn f(...) -> R needs { bloody.Sessions }`), or wire it at a root (`main` / `test`) with `provide { bloody.Sessions } { ... }` (or `provide { bloody.Sessions = MyLayer } { ... }`)
error: 1 definition(s) refused
```

**Fix:** provide `bloody.auth.SqlSessions` or [your own layer](../how-to/sessions.md).

### A service that nothing provides

```text
[check] rejected service_wiring: this call needs `tutorial.Motd`, which the enclosing definition does not hold — write `needs { tutorial.Motd }` on it, or provide it at the root (tutorial.all_routes) at main.blood:21:9 (expr 34)
  --> main.blood:21:9
   |
21 |         Route_for_get_motd(mut call)
  hint: add `needs { tutorial.Motd }` after the return type (`fn f(...) -> R needs { tutorial.Motd }`), or wire it at a root (`main` / `test`) with `provide { tutorial.Motd } { ... }` (or `provide { tutorial.Motd = MyLayer } { ... }`)
error: 1 definition(s) refused
```

**Fix:** provide a layer for it around the route.

### A forgotten check

```text
[check] rejected type_mismatch: expected `tutorial.Librarian`, found `bloody.CurrentUser` (tutorial.put_picks_by_book) at picks.blood:39:15 (expr 6)
  --> picks.blood:39:15
   |
39 |     save_pick(user, book, input.why)?
error: 1 definition(s) refused
```

**Fix:** call the function that makes the type, here `require_librarian`.

## Not refused

Some mistakes compile. [`bloody check`](cli.md#the-rules) finds four of them.
