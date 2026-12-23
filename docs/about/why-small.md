# Why it is small

Blood already ships HTTP, SQL and JSON. Bloody builds on them and adds only what most APIs need
and an ordinary function cannot do: reading a signature into a route, checks, error answers and
the API document.

That is why there is no dependency injection system, no middleware system and no role system of
Bloody's own. Blood's [services and layers](../how-to/blood-primer.md#services-and-layers), and
plain functions with types, do those jobs.

The rules for new features:

- Add something only when most APIs need it and an ordinary Blood function cannot do it.
- Prefer lifting a limit to adding a concept.
- Keep one way to do each job.
- Use what Blood ships. If a Blood release covers something here, ours goes.

The core knows nothing about its add-ons. `bloody.auth` and `bloody.once` use the same openings
that you can use.
