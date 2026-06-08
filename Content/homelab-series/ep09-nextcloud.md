# Episode 09 — Nextcloud

## My Notes

Nextcloud is the self-hosted Google Drive. But it's more than file storage — it syncs calendars and contacts to every device in the house via CalDAV/CardDAV. My wife opens the iOS Calendar app and sees the family calendar. She opens Contacts and sees the shared family address book. Neither of us uses Google for any of this.

**What lives in Nextcloud:**
- `Family` shared folder — documents, manuals, shared photos
- Family calendar — synced to iPhone natively via CalDAV
- Family address book — synced to iPhone natively via CardDAV
- Tasks app — shared to-do lists

**Storage on ZFS:** Nextcloud user data lives at `/mnt/data/nextcloud/data` (ZFS `tank/nextcloud`). The MariaDB database is also on ZFS at `/mnt/data/nextcloud/db`. The config files are on SSD for fast access. Compression ratio: 1.56× — Nextcloud stores a lot of text/documents that compress well.

**The overwrite config commands (mandatory):** without these three OCC commands, Nextcloud generates HTTP URLs from an HTTPS page, redirects break, and iOS CalDAV sync fails:
```bash
occ config:system:set overwriteprotocol --value="https"
occ config:system:set overwrite.cli.url --value="https://casamatamoros.duckdns.org:8443"
occ config:system:set overwritehost --value="casamatamoros.duckdns.org:8443"
```

**App passwords for iOS:** I use app-specific passwords for CalDAV/CardDAV on iOS devices instead of the main user password. Nextcloud calls them "device-specific passwords." They're generated per device in Settings → Security. Format is `xxxxx-xxxxx-xxxxx-xxxxx-xxxxx` (hyphens, not spaces — copy carefully).

**The HSTS/HA link issue:** Nextcloud is served under HTTPS at `casamatamoros.duckdns.org:8443`. The browser sets HSTS for that domain. If any link on the page uses `http://casamatamoros.duckdns.org`, the browser upgrades it to HTTPS and drops the port. This is why the HA link on the homepage uses the server's direct IP, not the domain name.

**Users:** em_admin (me, admin), mohit/mary/alberto (family users). All in the `family` group. Shared folder and shared calendar are shared with the group — not with individual users.

---

## Twitter Thread

**Tweet 1 (hook):**
My family's calendar syncs to every iPhone natively.
Contacts sync automatically.
Documents are accessible from anywhere.

We use Google for none of it.

Here's how Nextcloud replaced G Suite for a family of four. 🧵

(Episode 10 of my home server series)

---

**Tweet 2:**
Nextcloud is self-hosted file storage — think Google Drive, but on your server.

But the part most people miss: it also does CalDAV and CardDAV.

Open the iOS Calendar app → add a CalDAV account → your Nextcloud calendar syncs natively. No third-party app. No Google. iOS handles it.

---

**Tweet 3:**
The setup in docker-compose:

```yaml
nextcloud:
  image: nextcloud:latest
  ports:
    - "8090:80"
  volumes:
    - /mnt/data/nextcloud/data:/var/www/html/data
    - ./nextcloud/config:/var/www/html/config
    - ./nextcloud/apps:/var/www/html/custom_apps
  environment:
    - MYSQL_HOST=nextcloud-db
    - MYSQL_DATABASE=nextcloud
    - MYSQL_USER=nextcloud
    - MYSQL_PASSWORD=${NC_DB_PASSWORD}
```

User data lives in ZFS (`/mnt/data/nextcloud/data`). Config files on SSD.

---

**Tweet 4:**
After installation, 3 OCC commands are mandatory.

Without them: Nextcloud generates HTTP redirect URLs from inside an HTTPS page. Your browser clicks a link, Nextcloud redirects to `http://...` without the port, and you end up at the wrong place. CalDAV sync fails. iOS says "cannot verify account."

```bash
docker exec -u www-data nextcloud php occ \
  config:system:set overwriteprotocol --value="https"

docker exec -u www-data nextcloud php occ \
  config:system:set overwrite.cli.url \
  --value="https://[DUCKDNS_DOMAIN]:8443"

docker exec -u www-data nextcloud php occ \
  config:system:set overwritehost \
  --value="[DUCKDNS_DOMAIN]:8443"
```

Add these to your post-install checklist. I run them immediately after `docker compose up`.

---

**Tweet 5:**
Use app passwords for iOS CalDAV, not your main password.

Settings → Security → Devices & Sessions → create new app password.

Format: `xxxxx-xxxxx-xxxxx-xxxxx-xxxxx` (hyphens, not spaces).

Why: if you later add 2FA, app passwords still work. Main password stops working for device sync. Good habit from day one.

---

**Tweet 6:**
The family structure I use:

```
Group: family
Users: alberto, mary, [kids]

Shared folder: /Family → group: family → can edit
Shared calendar: Family → group: family
Shared address book: Family Contacts → group: family
```

Everyone sees the same shared content. Personal files stay private. One group update affects everyone.

---

**Tweet 7:**
iOS native calendar setup:

Settings → Calendar → Accounts → Add Account → Other → Add CalDAV Account

Server: `https://[DUCKDNS_DOMAIN]:8443`
Username: [nextcloud username]
Password: [app password]

iOS discovers all calendars from that account automatically. Takes 30 seconds.

---

**Tweet 8:**
iOS native contacts setup — same idea:

Settings → Contacts → Accounts → Add Account → Other → Add CardDAV Account

Same server URL, same credentials.

Your Nextcloud address book appears in the iOS Contacts app. Edit a contact on your phone, it syncs to the server and to everyone in the family group.

---

**Tweet 9:**
After any OCC config change, restart HA.

HA caches CalDAV state. If you change Nextcloud's OCC config, HA's calendar integration often goes stale and shows `unavailable`.

```bash
docker restart homeassistant
docker restart homeassistant-testing
```

Took me a while to connect these two. The fix is always the same.

---

**Tweet 10:**
Nextcloud apps worth installing:

- **Calendar** (built-in, just enable it)
- **Contacts** (built-in)
- **Tasks** — shared to-do lists synced to iOS Reminders
- **Notes** — markdown notes synced to phone

All of these sync to iOS natively via the same CalDAV/CardDAV or Nextcloud app. No extra services needed.

---

**Tweet 11:**
The storage efficiency on ZFS surprised me.

274MB of Nextcloud data compresses to 175MB at rest — 1.56× ratio.

Nextcloud stores a lot of text files, documents, and small configs. lz4 compression handles these well.

Over time, as photo and video storage grows, the ratio will drop — binary files don't compress much.

---

**Tweet 12:**
One gotcha: after `group:adduser`, always verify.

```bash
docker exec -u www-data nextcloud php occ \
  group:adduser family mary

# Verify immediately
docker exec -u www-data nextcloud php occ \
  user:info mary | grep group
```

`group:adduser` produces no output on success. If the session closes mid-command, it silently fails. Always verify. Always follow with `files:scan mary` so shared folders appear.

---

**Tweet 13:**
Next week: Vaultwarden.

Your own 1Password — self-hosted, compatible with the Bitwarden app on every platform, fully functional offline.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** My family's calendar and contacts sync to their iPhones. No Google involved.

My wife didn't change anything on her phone.

I added a CalDAV account pointing at our home server. Her iPhone Calendar app now shows our shared family calendar — dinner reservations, school events, appointments. I update it from my Mac. She sees it immediately on her phone.

Same with contacts. One address book. Shared. Stays in sync. Lives on our server.

This is Nextcloud — and the file storage is almost the least interesting part.

---

**Beyond file storage**

Nextcloud is usually described as "your own Google Drive." That's accurate but undersells it.

The features I use most aren't file storage — they're calendar and contact sync via CalDAV and CardDAV, the same protocols that Google Calendar and iCloud use. iOS supports them natively in Settings → Calendar → Accounts and Settings → Contacts → Accounts.

Once I add the CalDAV account to my wife's iPhone, her phone handles the sync automatically. No Nextcloud app. No third-party service. The same calendar app she's always used, now talking to our home server instead of Google.

---

**The storage architecture**

User files live on ZFS at `/mnt/data/nextcloud/data`. The MariaDB database that tracks metadata, shares, and user info lives on ZFS too. Config files are on the SSD — they're small and benefit from fast access.

ZFS compresses Nextcloud data at about 1.56× automatically. Nextcloud stores a lot of text files, documents, and thumbnails that compress well. My family's documents and calendar data take almost no real space.

---

**The configuration that took me time to learn**

Nextcloud doesn't know it's running behind a reverse proxy unless you tell it.

Without specific configuration, Nextcloud generates `http://` URLs from inside an `https://` page. iOS CalDAV rejects the mismatch. Redirects break. Links go to the wrong place.

Three commands fix this permanently:

```bash
# Tell Nextcloud it's behind HTTPS
occ config:system:set overwriteprotocol --value="https"

# Tell it the full external URL
occ config:system:set overwrite.cli.url --value="https://[DOMAIN]:8443"

# Tell it the host + port (needed for non-standard ports)
occ config:system:set overwritehost --value="[DOMAIN]:8443"
```

I've run these on every Nextcloud instance I've set up. They're on the post-install checklist now.

---

**App passwords for device sync**

For iOS CalDAV and CardDAV, I use app-specific passwords rather than the main account password.

Nextcloud calls them "device-specific passwords." They're generated in Settings → Security → Devices & Sessions. Each device gets its own password, which can be revoked individually if a phone is lost.

The practical reason to use them from day one: if you ever enable two-factor authentication, app passwords keep working and the main password stops working for device sync. Better to establish the habit before it becomes a requirement.

---

**Family sharing structure**

I created a `family` group in Nextcloud and added everyone to it. The shared folder, shared calendar, and shared address book are all shared with the group.

This means I add a contact once, and everyone in the family sees it. My wife adds an event to the family calendar, and I see it immediately. When my kids are old enough to manage their own accounts, I add them to the group.

The structure: one group, all shared resources attached to it, individual accounts with their own private files.

---

**The Home Assistant connection**

HA reads the Nextcloud calendar via CalDAV and displays upcoming events on our home dashboard. The same shared calendar that syncs to phones also shows up on the living room display.

One source of truth for family events. Phone calendar, home dashboard, and any future display I add all draw from the same place.

The tricky part: HA runs in host network mode and can't resolve Docker service names. I point it at the server's LAN IP and Nextcloud's exposed port — `http://192.168.1.200:8090/remote.php/dav/`. Not the container name, not the domain. The server's actual IP.

---

Next week: Vaultwarden. The self-hosted password manager that works with the Bitwarden app on every device — and why it requires HTTPS before it will do anything useful.

How does your family handle shared calendars and contacts today?

---

## Visuals Needed

1. **Nextcloud ecosystem diagram** — server → CalDAV/CardDAV → iOS Calendar + iOS Contacts + HA dashboard
2. **Folder/group structure** — group: family, shared folder, shared calendar, shared address book, private folders per user
3. **iOS CalDAV setup screenshot** — the Settings → Calendar → Add Account screen (sanitized)
4. **OCC commands code card** — the three mandatory post-install commands as a styled code block
