# Security

!!! warning
    Bloody is pre-alpha and builds on Blood, whose cryptography is unaudited. Do not protect
    anything valuable with it yet.

## What Bloody does

- A handler must state who may call it, or it does not compile.
- `CurrentUser` can only be made from a session that was looked up.
- Access is checked before the input is read.
- Values in `sql"..."` are sent as parameters.
- Server failures answer a plain `500`; the reason stays in your log.
- `bloody.auth` hashes passwords with Argon2id, stores only hashes of tokens, and limits
  password tries for each email.

## What stays with you

- **Ownership.** `CurrentUser` says who calls, not what they own. Put the owner in every query,
  and answer `404` for another user's record.
- **TLS and limits by address:** a [proxy](../how-to/deploying.md).
- **Secrets**, such as a JWT secret, and backups of the database.
- **Public routes.** `/docs` and `/openapi.json` show your whole API to anyone. To hide them,
  block them in the proxy.
- **The `/docs` page** runs scripts from the jsDelivr CDN, pinned by version and hash.

## Report a vulnerability

Please do not open a public issue. Use **Security > Report a vulnerability** on
[the repository](https://github.com/onurceri/bloodyapi/security), and say what you did, what
happened and which version you used. Only the latest release gets fixes.

A problem in Blood itself, such as in its HTTP server or its cryptography, belongs to
[Blood](https://github.com/anomalyco/blood).
