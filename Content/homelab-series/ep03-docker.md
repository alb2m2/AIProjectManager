# Episode 03 — Docker & Compose

## My Notes

Docker is the layer that makes running 33 containers on one machine manageable. That's the actual count in my setup — 33 named services in one compose file. Without it, every service would be installed directly on the OS, with its own Python version, its own dependencies, its own config that might conflict with the next service's config. Dependency hell.

With Docker, each service is a sealed container. Navidrome doesn't know Nextcloud exists. If I delete the Jellyfin container, the OS has no idea Jellyfin was ever installed. No residue.

**The mental model that helped me:** a container is like a shipping container. Standardized box. Can carry anything inside. Ships to any ship (any Linux server). The ship doesn't care what's in the box, and the boxes don't interfere with each other.

**docker-compose** is the part that made this actually usable. Instead of typing `docker run` commands with 20 flags for each service, I describe all 33 containers in one YAML file. `docker compose up -d` starts everything. `docker compose down` stops everything. `docker compose logs navidrome` shows just navidrome's output. If my server had to be rebuilt from scratch today, that file is the first thing I'd copy.

**The `.env` file:** I keep all passwords, tokens, and IPs in `.env.local`, symlinked as `.env` so I never need to pass `--env-file`. The compose file references them as `${VARIABLE}`. I never hardcode credentials in a file that might end up somewhere I don't control.

**Volumes are the most important concept to understand:** when a container is deleted, all data inside it is gone. Volumes mount a folder from the host into the container. Nextcloud's data lives at `/mnt/data/nextcloud/data` on the ZFS pool — not inside the container. Delete the Nextcloud container, recreate it with a newer image, and all the data is still there.

**What I got wrong initially:** I didn't understand volumes and accidentally wiped a test database while trying to upgrade a container. I thought "recreating the container" was safe. It's not — unless the data is in a volume on the host. Nothing irreplaceable was lost, but the lesson stuck immediately.

**Docker networking — the part most guides skip:**
When docker-compose starts your stack, it creates a private virtual network and puts all your services on it. Containers on the same network can reach each other by their service name — Docker runs a DNS resolver internally that maps service names to container IPs. `nextcloud-db:3306` works because Docker resolves `nextcloud-db` to whatever IP that container has, automatically, even if the IP changes.

Port mapping (`ports: - "8090:80"`) is different — that punches a hole from the host to the container. `8090` on the host forwards to `80` inside the container. That's how your browser reaches services. But container-to-container traffic stays inside the Docker network and never touches the host.

`172.18.0.1` is the Docker bridge gateway — the host's IP address as seen from inside any container. When a container needs to reach something running directly on the host (like AdGuard in host mode), it uses this IP. This is why WireGuard's `WG_DEFAULT_DNS=172.18.0.1` works: DNS queries from the VPN tunnel reach AdGuard on the host via the bridge gateway. I spent hours debugging WireGuard DNS before I found this one.

`network_mode: host` removes the container from the virtual network entirely — it shares the host's network stack directly. Three services in my stack use this: HA (needs mDNS/Zeroconf to discover local devices), AdGuard (needs to bind port 53 on the host's real IP), and Music Assistant (multi-room audio discovery). The tradeoff: host-mode containers can't be reached by service name from other containers.

---

## Twitter Thread

**Tweet 1 (hook):**
I run 33 containers on one machine.

They don't interfere with each other. If one crashes, the others don't notice. I can delete and recreate any of them in 30 seconds.

The reason: Docker. Here's how it works and why it changes everything. 🧵

(Episode 4 of my home server series)

---

**Tweet 2:**
The problem Docker solves:

Service A needs Python 3.9.
Service B needs Python 3.11.
Both installed directly on Ubuntu? Conflict.

Docker gives each service its own isolated environment. They can have different dependencies, different configs, different everything — and they never interact.

---

**Tweet 3:**
The mental model that clicked for me:

A Docker container is like a shipping container.

Standardized box. Can hold anything inside. Runs on any Linux server. The server doesn't care what's in the box, and the boxes don't care about each other.

Immich is one box. Nextcloud is another box. They share the same ship but never touch.

---

**Tweet 4:**
Starting a container used to look like this:
```bash
docker run -d \
  --name nextcloud \
  -p 8090:80 \
  -v /mnt/data/nextcloud:/var/www/html/data \
  -e MYSQL_HOST=nextcloud-db \
  nextcloud:latest
```

And that's a simple one. Complex services have 10+ flags.

There's a better way.

---

**Tweet 5:**
docker-compose lets you describe all your services in one YAML file.

```yaml
services:
  nextcloud:
    image: nextcloud:latest
    ports:
      - "8090:80"
    volumes:
      - /mnt/data/nextcloud:/var/www/html/data
    environment:
      - MYSQL_HOST=nextcloud-db
```

Readable. Version-controlled. One file for your entire stack.

---

**Tweet 6:**
With a compose file, these are your most-used commands:

```bash
docker compose up -d          # start everything
docker compose down           # stop everything
docker compose restart nginx  # restart one service
docker compose logs -f immich # follow one service's logs
docker compose ps             # see what's running
```

That's genuinely 80% of what you need day-to-day.

---

**Tweet 7:**
Secrets and config in a .env file.

Never put passwords directly in the compose file. Instead:

```bash
# .env.local
DB_PASSWORD=hunter2
DUCKDNS_TOKEN=abc123
SERVER_IP=192.168.1.200
```

Reference them in compose:
```yaml
environment:
  - MYSQL_PASSWORD=${DB_PASSWORD}
```

One file to update. Never hardcoded. Never accidentally committed.

---

**Tweet 8:**
The most important concept: volumes.

Everything inside a container is temporary. Delete the container → data gone.

Volumes mount a folder from your host machine into the container:
```yaml
volumes:
  - /mnt/data/photos:/usr/src/app/upload
```

The photos live on your host. Delete the container, recreate it — photos still there.

This is what separates "data" from "the app."

---

**Tweet 9:**
I learned this lesson the hard way.

Early on I deleted a container without understanding volumes. The database inside was gone.

It was only a test database. But it taught me to always ask: "where does this service's data actually live?"

Answer: on the host, in a volume. Never inside the container.

---

**Tweet 10:**
Containers talk to each other by name.

docker-compose creates a private virtual network and puts all your services on it. Docker runs a DNS resolver internally that maps service names to IPs.

```yaml
# nextcloud-db is the service name
MYSQL_HOST=nextcloud-db
```

Nextcloud reaches its database at `nextcloud-db:3306`. No IPs. No hardcoding.

---

**Tweet 10b:**
Port mapping is different from container-to-container networking.

```yaml
ports:
  - "8090:80"  # host:container
```

This punches a hole from the outside world into the container. Port 8090 on your server → port 80 inside Nextcloud.

Container-to-container traffic (Nextcloud → its database) stays on the internal Docker network. It never touches the host.

---

**Tweet 10c:**
`172.18.0.1` — memorize this IP.

It's the Docker bridge gateway: the host machine's address as seen from inside any container.

When a container needs to reach something running directly on the host — not in Docker — it uses this IP.

Real example: WireGuard peers need DNS. AdGuard runs in host mode. `WG_DEFAULT_DNS=172.18.0.1` → queries reach AdGuard on the host via the bridge. ✅

---

**Tweet 10d:**
`network_mode: host` is the exception to all of this.

A host-mode container shares the host's network stack directly — no virtual network, no bridge.

Two services use it in my setup:
- **AdGuard** — needs to bind port 53 on the host's real IP
- **Home Assistant** — needs to hear mDNS/Zeroconf device broadcasts

Tradeoff: host-mode containers can't be reached by service name from other containers. Use only when the service genuinely needs raw network access.

---

**Tweet 11:**
If a service is unhealthy, you can check in seconds:

```bash
# See logs
docker compose logs -f nextcloud

# Exec into the container
docker exec -it nextcloud bash

# Check resource usage
docker stats
```

It's like SSH-ing into a tiny isolated computer for that one service.

---

**Tweet 12:**
My entire stack starts with one command:

```bash
cd ~/ha-project && docker compose up -d
```

33 containers. All started in the correct order (compose handles dependencies). Takes about 60 seconds.

This is also my recovery procedure after a reboot or power cut.

---

**Tweet 13:**
The compose file is the single source of truth for my entire setup.

Every service, every port, every volume, every environment variable — it's all there. I can read it and understand what's running.

If my server exploded today and I had to rebuild on new hardware, I'd have everything running again in under an hour.

---

**Tweet 14:**
Next week: ZFS storage.

The filesystem that protects my data from silent corruption and makes disk failures a maintenance task instead of a disaster.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** How I run 33 containers on one machine without them interfering with each other

When I tell people my home server runs 33 containers, the usual question is: how do they not conflict?

Different apps want different versions of the same libraries. Different services want to listen on the same ports. On a regular computer, installing that many things is a good way to spend a weekend untangling dependency conflicts.

Docker solves this. Completely.

---

**The shipping container analogy**

Docker containers are exactly what the name suggests: containers.

Each service lives in its own sealed environment. Navidrome doesn't know Nextcloud exists. Home Assistant can't interfere with Vaultwarden. Each container has its own filesystem, its own libraries, its own version of Python or Node or whatever runtime it needs.

The analogy that helped me: a shipping container. Standardized box. Can hold anything inside. Ships to any port (any Linux server). The ship doesn't care what's in each container, and the containers don't interact with each other.

My server is the ship. Each service is a container. They all run on the same machine but live completely separate lives.

---

**docker-compose: the part that makes it practical**

Docker itself gives you the containers. docker-compose gives you a sane way to manage all of them at once.

Without it, starting each service means typing a `docker run` command with 10–20 flags — network settings, port mappings, environment variables, volume mounts. Do that for 15 services and it becomes unmanageable fast.

With docker-compose, you describe every service in one YAML file. Ports, volumes, environment variables, dependencies — all in one place, readable, version-controlled.

Starting my entire stack — 33 containers — is one command: `docker compose up -d`. Stopping everything: `docker compose down`. Checking what's running: `docker compose ps`. Following the logs of one service: `docker compose logs -f nextcloud`.

That file is the complete picture of my setup. If the server died tomorrow and I had to rebuild on new hardware, the compose file plus a copy of the data is everything I need.

That's genuinely most of what I do day-to-day.

---

**The concept that matters most: volumes**

This is the thing I wish someone had explained clearly before I started.

Everything inside a Docker container is temporary. If you delete a container and recreate it, everything that was inside it is gone. Including your database. Including your photos. Including your configuration.

Volumes are how you separate "the app" from "your data."

A volume mounts a folder from your host machine into the container. Nextcloud's files live at `/mnt/data/nextcloud` on my host machine. The Nextcloud container sees them at `/var/www/html/data` inside the container. But they live on the host.

If I delete the Nextcloud container and recreate it — maybe to upgrade to a new version — all the files are still there. The container was just the app. The data was always on the host.

I learned this the hard way. I was upgrading a container and "recreated" it without thinking about where the database lived. It was inside the container, not in a volume. Gone. It was test data — nothing irreplaceable — but I haven't made that mistake since. Now every piece of data I care about lives in a bind mount on the host before the service goes anywhere near production.

The rule I follow: every piece of data I care about lives in a volume. Apps live in containers. Data lives on the host.

---

**How containers find each other on the network**

This is the part most Docker guides gloss over, and it confused me for longer than it should have.

When docker-compose starts your stack, it creates a private virtual network and attaches every service to it. Docker runs an internal DNS resolver that maps service names to container IPs. When Nextcloud needs to connect to its database, it just uses `nextcloud-db:3306` — the service name from the compose file. Docker resolves it to the right container, wherever it happens to be.

Port mapping (`ports: - "8090:80"`) is a different thing entirely. It creates an entry point from outside Docker into a specific container. Port 8090 on your server forwards to port 80 inside the Nextcloud container. That's how your browser reaches it. But Nextcloud talking to its own database never uses this path — that traffic stays entirely on the internal Docker network.

There's one IP address worth memorizing: `172.18.0.1`. This is the Docker bridge gateway — the host machine's address as seen from inside any container. When a container needs to reach something running directly on the host (not inside Docker), it uses this IP. In my setup, WireGuard peers use `172.18.0.1` as their DNS server so their queries reach AdGuard, which runs directly on the host.

The exception is `network_mode: host`. A host-mode container bypasses the virtual network entirely and shares the host's networking stack directly. Three services in my setup use this: AdGuard (needs to bind port 53 on the real host IP), Home Assistant (needs to hear mDNS and Zeroconf broadcasts from local devices), and Music Assistant (needs network discovery for multi-room audio). The tradeoff: host-mode containers can't be reached by service name from other containers in the Docker network.

---

**Secrets in a .env file**

My docker-compose file references dozens of passwords, API tokens, and configuration values. None of them are written directly in the file.

Instead, they live in a `.env.local` file. The compose file references them as variables: `${DB_PASSWORD}`, `${DUCKDNS_TOKEN}`. The actual values are in one place, clearly separated from the service definitions.

This matters for two reasons: it's easy to change a password without hunting through multiple files, and the compose file can be shared or version-controlled without exposing credentials.

---

**The payoff**

My compose file is the complete picture of my entire setup.

Every service. Every port. Every volume. Every environment variable. 15 services described in one file.

If my server died today and I had to rebuild on new hardware, I'd copy that file and my data, run `docker compose up -d`, and have everything running in under an hour.

That's the real value. Not just convenience — resilience. The setup is documented in executable form.

---

Next week: ZFS storage. The filesystem running underneath all of this — and why it's the reason I'm not afraid of hard drive failures.

What's the part of Docker that's felt most confusing to you? I'll try to cover it in a future post.

---

## Visuals Needed

1. **Container isolation diagram** — side-by-side: "Without Docker" (apps fighting over shared libraries) vs. "With Docker" (sealed boxes)
2. **Volume concept diagram** — container pointing into host filesystem, showing data persists when container is deleted
3. **docker-compose file snippet** — styled code card showing the structure: services, ports, volumes, environment
4. **Stack startup diagram** — `docker compose up -d` → 15 containers starting in order
5. **Docker networking diagram** — virtual bridge network with containers talking by name internally, port mapping exposing services to the host, 172.18.0.1 as gateway, and two host-mode containers (AdGuard, HA) sitting outside the bridge
