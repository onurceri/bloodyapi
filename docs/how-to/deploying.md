# Deploying

!!! warning
    Bloody and Blood are pre-alpha, and Blood's cryptography is unaudited. Do not protect
    anything valuable with them yet.

A deployment has three parts: your binary, a proxy in front of it, and a supervisor that
restarts it.

## Build

Build on the same kind of system as the server:

```sh
blood build tutorial.main -o app
```

## A proxy for TLS

Bloody speaks plain HTTP on `127.0.0.1`. With [Caddy](https://caddyserver.com), which gets and
renews certificates itself, this `Caddyfile` is enough:

```text
api.example.com {
	reverse_proxy 127.0.0.1:8080
}
```

## Limits by client address

Blood does not give handlers the client's address, so only the proxy can limit by address.
Plain Caddy has no rate limiter. [nginx](https://nginx.org) has one. This allows each address 10
requests a minute to sign up and sign in, with short bursts:

```nginx
# One bucket for each client address.
limit_req_zone $binary_remote_addr zone=signin:10m rate=10r/m;

server {
    listen 443 ssl;
    server_name api.example.com;
    ssl_certificate     /etc/nginx/certs/fullchain.pem;
    ssl_certificate_key /etc/nginx/certs/privkey.pem;

    client_max_body_size 1m;

    location ~ ^/(users|sessions)$ {
        limit_req zone=signin burst=5 nodelay;
        limit_req_status 429;
        proxy_pass http://127.0.0.1:8080;
    }

    location / {
        proxy_pass http://127.0.0.1:8080;
    }
}
```

The proxy's own `429` answers are not problem details and have no `code`.

Bloody's limit on password guesses is by email, and stays in force behind the proxy.

## A supervisor

A handler that divides by zero or overflows ends the whole process, with exit code `101`. A
handler that computes `100 / days`, asked for zero days, gives the client no answer and writes:

```text
blood trap: division_by_zero in tutorial:tutorial.get_shares_by_days at share.blood:6
```

Run the server under something that starts it again. With systemd, for example in
`/etc/systemd/system/myapi.service`:

```ini
[Unit]
Description=My Bloody API
After=network.target
StartLimitIntervalSec=0

[Service]
User=myapi
WorkingDirectory=/srv/myapi
ExecStart=/srv/myapi/app
Environment=PORT=8080
Environment=DATABASE=/srv/myapi/app.db
Restart=on-failure
RestartSec=1

[Install]
WantedBy=multi-user.target
```

`Restart=on-failure` restarts after a crash, and not after a clean stop with exit code `0`.
`StartLimitIntervalSec=0` keeps systemd from giving up after five crashes in ten seconds.

## The database

SQLite keeps the data in `DATABASE` and, while running, in files next to it. Keep them on a
local disk that survives a redeploy, and back them up with
[SQLite's own tools](https://www.sqlite.org/backup.html). Copying the file of a running server
can give a broken copy.

Run one server for one SQLite database. It uses several threads ([workers](settings.md#workers)).
The [job workers](jobs.md#in-production) are separate processes beside it. For several servers,
use [Postgres](postgres.md).

Migrations run when the app starts. Never change one that has run.
