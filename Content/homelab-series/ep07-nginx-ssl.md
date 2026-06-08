# Episode 07 — nginx + SSL

## My Notes

nginx is the reverse proxy that sits in front of all my services and handles HTTPS. Without it, every service is just `http://192.168.1.200:PORT` — unencrypted, memorable only to me, and not accessible from outside without knowing the port. With nginx, it's `https://casamatamoros.duckdns.org:4433` — encrypted, proper certificate, works from anywhere.

**What a reverse proxy does:** instead of connecting directly to a service, the browser connects to nginx. nginx figures out which service you're asking for (based on the domain and port) and forwards the request. The browser only ever talks to nginx, which handles the TLS encryption.

**The multi-port strategy:** I have one DuckDNS domain (`casamatamoros.duckdns.org`). DuckDNS free tier doesn't support subdomains of subdomains — so I can't have `immich.casamatamoros.duckdns.org`. The solution: different ports for different services.
- `:443` → Vaultwarden
- `:4433` → Immich
- `:8443` → Nextcloud

**SSL certificates:** Let's Encrypt is the standard recommendation, but it fails with DuckDNS because of CAA record lookups returning SERVFAIL. I use ZeroSSL instead with DNS validation via acme.sh. The cert is installed in nginx and auto-renews via a cron hook that restarts nginx-proxy.

**The Docker DNS resolver bug (and fix):** nginx resolves container hostnames like `immich-server` at startup and caches the IP. If a container is recreated and gets a new IP, nginx returns 502 until it's restarted. Fix: add `resolver 127.0.0.11 valid=30s ipv6=off;` to the nginx http block and use variables in `proxy_pass` (`set $upstream immich-server;`). With variables, nginx re-resolves via Docker's internal DNS every 30 seconds.

**WebSocket for Vaultwarden:** the `/notifications/hub` location needs `proxy_http_version 1.1` and the Upgrade/Connection headers. Without this, Bitwarden app notifications don't work.

**Immich upload size:** `client_max_body_size 50000M` — you're uploading photos and videos, some of which are large. The default nginx limit is 1MB. Forgetting this causes mysterious 413 errors when uploading.

**The lesson that sticks:** never configure a secondary DNS on devices. With `resolver 127.0.0.11`, nginx uses Docker's internal DNS. With a secondary DNS (1.1.1.1) on the Mac, `casamatamoros.duckdns.org` resolves to the public IP → ports not forwarded from internet → 502. One DNS server for everything.

---

## Twitter Thread

**Tweet 1 (hook):**
Every service on my home server has a valid HTTPS certificate.

No "your connection is not private" warnings. No clicking through browser errors.

One nginx container handles TLS for everything. Here's how it works. 🧵

(Episode 8 of my home server series)

---

**Tweet 2:**
Without a reverse proxy, my services look like this:

```
http://192.168.1.200:8123  → Home Assistant
http://192.168.1.200:4533  → Navidrome
http://192.168.1.200:8096  → Jellyfin
```

No HTTPS. No real domain names. The Bitwarden iOS app refuses to connect. The Nextcloud desktop app complains constantly.

Some apps flat-out require HTTPS. There's no getting around it.

---

**Tweet 3:**
A reverse proxy sits between the browser and the service.

Browser → nginx (handles HTTPS) → service (plain HTTP internally)

The browser only talks to nginx. nginx decrypts the request, forwards it internally, encrypts the response back.

Services don't need their own SSL certs. nginx handles all of it.

---

**Tweet 4:**
My setup: one nginx container, multiple server blocks.

I have one DuckDNS domain. DuckDNS free doesn't support nested subdomains. So I use different ports:

```
casamatamoros.duckdns.org:443  → Vaultwarden
casamatamoros.duckdns.org:4433 → Immich
casamatamoros.duckdns.org:8443 → Nextcloud
```

One cert. Three services. Three ports.

---

**Tweet 5:**
SSL certificates via ZeroSSL + acme.sh.

Let's Encrypt is the usual recommendation — but it fails with DuckDNS. DuckDNS nameservers return SERVFAIL on CAA DNS lookups. Let's Encrypt sees that as a failure and won't issue the cert. Every tutorial that says "use Let's Encrypt" is quietly wrong here.

ZeroSSL works:
```bash
~/.acme.sh/acme.sh --issue \
  --dns dns_duckdns \
  -d casamatamoros.duckdns.org \
  --server zerossl \
  --dnssleep 30
```

DNS validation: acme.sh adds a TXT record to DuckDNS automatically, proves domain ownership, gets the cert. I wasted an afternoon before I found this.

---

**Tweet 6:**
Auto-renewal via acme.sh hook:
```bash
~/.acme.sh/acme.sh --install-cert \
  -d casamatamoros.duckdns.org \
  --cert-file ~/ha-project/ssl/fullchain.crt \
  --key-file  ~/ha-project/ssl/key.pem \
  --reloadcmd "docker restart nginx-proxy"
```

Every 60 days acme.sh renews the cert and restarts nginx automatically. I've never manually renewed a cert.

---

**Tweet 7:**
The nginx server block for Immich:

```nginx
server {
  listen 4433 ssl;
  server_name casamatamoros.duckdns.org;

  ssl_certificate     /etc/ssl/fullchain.crt;
  ssl_certificate_key /etc/ssl/key.pem;

  client_max_body_size 50000M;   # for large video uploads
  proxy_read_timeout 600s;

  location / {
    set $upstream immich-server;
    proxy_pass http://$upstream:2283;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto https;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
  }
}
```

---

**Tweet 8:**
The `set $upstream` variable is not optional.

I learned this after Immich started returning 502 for no apparent reason. Everything looked healthy. Immich container: running. nginx container: running.

Root cause: I recreated the Immich container. Docker gave it a new IP. nginx was still routing to the old IP it had cached at startup.

Without the variable: nginx caches the IP forever. With `set $upstream` + `resolver 127.0.0.11 valid=30s`: nginx re-resolves via Docker DNS every 30 seconds. Container restarts become invisible.

---

**Tweet 9:**
Vaultwarden needs WebSocket support for notifications:

```nginx
location /notifications/hub {
  set $upstream vaultwarden;
  proxy_pass http://$upstream:80;
  proxy_http_version 1.1;
  proxy_set_header Upgrade $http_upgrade;
  proxy_set_header Connection "upgrade";
}
```

Without this: Bitwarden app connects but push notifications never arrive. Easy to miss, annoying to debug later.

---

**Tweet 10:**
The cert needs to be mounted into the nginx container:

```yaml
nginx-proxy:
  volumes:
    - ./ssl/fullchain.crt:/etc/ssl/fullchain.crt:ro
    - ./ssl/key.pem:/etc/ssl/key.pem:ro
```

This is the mistake I've seen people make most often: they issue the cert correctly but forget to mount it. nginx fails to start. Confusing error message.

---

**Tweet 11:**
A lesson that cost me hours:

Secondary DNS on any device breaks this entire setup.

If a Mac has DNS: 192.168.1.200 + fallback 1.1.1.1:
Sometimes it falls back → `casamatamoros.duckdns.org` resolves to public router IP → ports not forwarded → 502.

Fix: one DNS server only — AdGuard at 192.168.1.200. AdGuard uses 8.8.8.8/1.1.1.1 upstream. Devices need nothing else.

---

**Tweet 12:**
The full picture so far:

Device → AdGuard DNS → resolves domain to 192.168.1.200
Device → nginx (port 443/4433/8443) → TLS terminated
nginx → Docker container (plain HTTP internally)

Every layer has a job. This layer handles encryption.

---

**Tweet 13:**
Next week: Home Assistant.

The automation layer that ties everything together — and why I moved it off SQLite to PostgreSQL after the first week.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** How every service on my home server got HTTPS — and the bug that took me hours to find

When I first got my home server running, accessing services looked like this: `http://192.168.1.200:8096` for Jellyfin, `http://192.168.1.200:4533` for Navidrome, `http://192.168.1.200:2283` for Immich.

It worked. But it wasn't good enough.

The Bitwarden iOS app refused to connect to Vaultwarden over plain HTTP. The Nextcloud desktop app nagged about insecure connections. Some services broke features that only worked over HTTPS — service workers, clipboard access, camera access for Immich.

I needed real HTTPS. Here's how I set it up, and the bug that surprised me once it was running.

---

**What a reverse proxy does**

A reverse proxy is a single entry point that handles HTTPS and forwards requests to the right service.

Instead of the browser connecting directly to Immich (which speaks plain HTTP internally), the browser connects to nginx. nginx terminates the TLS encryption, reads the request, and forwards it to the right container over plain HTTP on the internal Docker network. The browser sees a valid HTTPS connection. The service never needs to handle certificates.

One nginx container. One certificate. All services get HTTPS.

---

**The domain and port strategy**

My DuckDNS domain is `casamatamoros.duckdns.org`. DuckDNS free tier supports one subdomain — so I can't create `immich.casamatamoros.duckdns.org` or `nextcloud.casamatamoros.duckdns.org`.

Instead, I use different ports for different services:
- `:443` → Vaultwarden (the default HTTPS port)
- `:4433` → Immich
- `:8443` → Nextcloud

One certificate covers the domain at all ports. The nginx config has a separate server block for each port, each routing to a different container.

---

**SSL certificates: why ZeroSSL instead of Let's Encrypt**

Let's Encrypt is the standard recommendation. It doesn't work with DuckDNS.

During certificate issuance, Let's Encrypt does a CAA DNS lookup to verify the domain is allowed to issue certs. DuckDNS nameservers return SERVFAIL on CAA queries. Let's Encrypt interprets this as a rejection.

ZeroSSL, using DNS validation via the `acme.sh` client, works correctly. I run one command to issue the certificate; acme.sh adds a temporary TXT record to DuckDNS to prove domain ownership, gets the cert, removes the record. Auto-renewal runs every 60 days via a cron hook that also restarts nginx automatically.

I've never manually renewed a certificate.

---

**The bug that took hours: cached upstream IPs**

This one surprised me.

nginx resolves container hostnames like `immich-server` when it starts, and caches the IP address. Docker containers get new IP addresses when they're recreated. If Immich is recreated — for an update, for a config change, for any reason — it might get `172.18.0.15` instead of `172.18.0.12`. nginx still sends requests to `.12`. Returns 502.

The fix looks simple, but the reasoning matters: if you use a variable in `proxy_pass`, nginx must resolve the hostname dynamically using the configured resolver rather than caching it at startup.

```nginx
http {
  resolver 127.0.0.11 valid=30s ipv6=off;

  location / {
    set $upstream immich-server;
    proxy_pass http://$upstream:2283;
  }
}
```

`127.0.0.11` is Docker's internal DNS server. `valid=30s` means nginx re-checks the IP every 30 seconds. Container restarts become invisible. Without the variable, nginx ignores the resolver entirely.

This is now in my standard nginx template. Every new client setup gets it from day one.

---

**Details that matter**

A few things that caused me real debugging sessions:

**Upload size limit.** nginx's default maximum request size is 1MB. When I tried to upload a video to Immich, it failed with a 413 error. The fix: `client_max_body_size 50000M` on the Immich server block. Photos and videos are large. The default is wrong for this use case.

**WebSocket headers.** Vaultwarden uses WebSockets for real-time push notifications. nginx needs specific headers to proxy WebSocket connections correctly. Without them, the app connects but notifications never arrive. It works silently for weeks until you notice notifications aren't coming through.

**Volume mounts for the cert.** This seems obvious, but: the certificate lives on the host machine. nginx runs in a Docker container. The cert needs to be explicitly mounted into the container. Forgetting the volume mount means nginx starts without the cert and fails silently or refuses to start.

---

**The networking stack so far**

At this point in the series, the networking picture is complete:

- **AdGuard** (ep05): DNS filtering + resolves local domains to the server's LAN IP
- **WireGuard** (ep06): encrypted tunnel for remote access, no ports exposed
- **nginx** (ep07): terminates TLS, routes HTTPS requests to the right service

Everything above this layer — Home Assistant, Nextcloud, Immich, all of it — sits behind these three pieces. The services themselves are plain HTTP internally. The network stack handles security.

---

Next week: Home Assistant. The automation layer that reads from Nextcloud, controls lights, and runs on PostgreSQL instead of the SQLite database it ships with by default.

What's been the hardest part of HTTPS configuration in your experience — cert management, nginx config, or something else?

---

## Visuals Needed

1. **Reverse proxy flow diagram** — browser → nginx (TLS) → container (HTTP), showing the encryption boundary
2. **Multi-port routing diagram** — one domain, three ports, three different containers
3. **nginx config code card** — the complete server block for Immich with the resolver + variable highlighted
4. **Before/after the upstream variable bug** — showing old IP cached vs. dynamic re-resolution every 30s
