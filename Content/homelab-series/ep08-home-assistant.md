# Episode 08 — Home Assistant

## My Notes

Home Assistant is the automation brain of the house. It talks to every smart device — lights, locks, thermostat, speakers, sensors — and lets you build automations that connect them. It reads my Nextcloud calendar to show family events on the dashboard. It controls the Sonos speakers via Music Assistant. It runs on my server as a Docker container.

**Why PostgreSQL instead of SQLite:**
HA ships with SQLite as the recorder database (where it stores all sensor history). SQLite is fine for light use, but it's a single file that gets written constantly, grows without bound, and gets slow. I moved to PostgreSQL on day one. PostgreSQL handles concurrent writes better, purges old data cleanly, and keeps the `home-assistant_v2.db` file from ballooning. The SQLite file still exists but HA ignores it — it's just legacy.

**network_mode: host:**
HA runs in host networking mode, not bridge mode. This is required for device discovery protocols like mDNS, Zeroconf, and SSDP. If HA is in bridge mode, it can't discover Lutron hubs, Sonos speakers, or other devices via broadcast. Host mode means HA has direct access to all network interfaces.

**The Lutron Caseta integration:**
Three-step API flow — start config entry, submit hub IP, press the physical button on the hub. HA discovers all devices (lights, switches, scenes) automatically from the hub. No Lutron cloud required. The hub just has to be on the same network segment.

**CalDAV connection to Nextcloud:**
HA reads the Nextcloud family calendar via CalDAV. Shows events on dashboards. The correct URL is `http://[SERVER_IP]:8090/remote.php/dav/` — using the host's LAN IP and Nextcloud's exposed port, because HA runs in host network mode and can't resolve Docker service names.

**The dashboard:**
I have a Lovelace dashboard for the wall tablet: sections view, 3 columns, tile cards with dimmer sliders. Bubble Card v3 for some UI elements. The tablet user has a restricted account — can control lights but can't see admin panels or automation configuration.

**HA versions and breaking changes:**
HA updates almost every month. I keep a testing instance (port 8124) to validate updates before applying them to production (port 8123). The test instance shares the same PostgreSQL server but uses a separate database (`ha_testing`).

---

## Twitter Thread

**Tweet 1 (hook):**
I say "turn off all the lights" before bed.

Every light in the house turns off. The thermostat adjusts. The lock confirms it's locked.

This runs on my home server, not in the cloud. Here's how Home Assistant works. 🧵

(Episode 9 of my home server series)

---

**Tweet 2:**
Home Assistant is open-source home automation software.

It connects to everything: Philips Hue, Lutron Caseta, Sonos, Ecobee, Samsung TVs, Ring doorbells, and thousands of other devices.

Automations run locally on your server — no cloud subscription, no latency, no outage when the internet goes down.

---

**Tweet 3:**
In Docker, HA needs one special setting:

```yaml
homeassistant:
  network_mode: host
```

Host networking gives HA direct access to your network interfaces.

Without it, HA can't discover devices via mDNS or Zeroconf — the broadcast protocols that Sonos, Lutron, and most local devices use. They just won't show up.

---

**Tweet 4:**
The default database is SQLite. Don't use it long-term.

HA records every sensor value, every state change, every event. That file grows constantly. SQLite gets slow. Recovery from corruption is painful.

I use PostgreSQL:
```yaml
# configuration.yaml
recorder:
  db_url: postgresql://homeassistant:password@127.0.0.1:5432/ha_production
```

PostgreSQL handles high-frequency writes cleanly and purges old data efficiently.

---

**Tweet 5:**
I run two HA instances:

- Port 8123: production (what the family uses)
- Port 8124: testing (where I try updates and new integrations)

Both share the same PostgreSQL server, different databases.

When HA releases a monthly update: test it on 8124 first. If nothing breaks, update 8123. The family never sees a broken dashboard.

---

**Tweet 6:**
HA reads our family calendar from Nextcloud via CalDAV.

```yaml
# configuration.yaml
calendar:
  - platform: caldav
    url: http://192.168.1.200:8090/remote.php/dav/
    username: em_admin
    password: !secret nextcloud_password
```

Because HA runs in host network mode, it can't resolve Docker service names. Use the server's LAN IP + the exposed port.

---

**Tweet 7:**
The Lutron Caseta integration took 3 API calls:

```bash
# 1. Start the config flow
POST /api/config/config_entries/flow
{"handler": "lutron_caseta"}

# 2. Submit the hub IP
POST /api/config/config_entries/flow/{id}
{"host": "192.168.1.X"}

# 3. Complete after pressing hub button
POST /api/config/config_entries/flow/{id}
{}
```

HA discovers all lights, switches, and scenes automatically. No cloud. The hub just has to be on the network.

---

**Tweet 8:**
Users in HA have different permission levels.

```
em_admin   → full admin (Alberto only)
mohit      → standard user
nisha      → standard user
tablet     → restricted (controls lights, can't touch config)
```

The tablet in the living room is always logged in as `tablet`. It can control devices but can't see automations or settings. Family members can't accidentally break things.

---

**Tweet 9:**
The tablet dashboard: Lovelace sections view.

3 columns. Tile cards with inline dimmer sliders. Room-by-room layout.

Bubble Card for grouped rooms. The whole thing was built by writing directly to HA's storage files — the API endpoints for Lovelace return 404 in HA 2026. Direct file edit is the only reliable method.

---

**Tweet 10:**
A useful automation pattern: presence + time.

```yaml
automation:
  trigger:
    - platform: time
      at: "23:00:00"
  condition:
    - condition: state
      entity_id: group.family
      state: "home"
  action:
    - service: light.turn_off
      target:
        entity_id: all
```

When it's 11pm and someone is home → turn off all lights. Simple logic, runs locally, no cloud.

---

**Tweet 11:**
HA connects to Music Assistant natively.

I can say "play jazz in the kitchen" via an automation, a dashboard button, or a voice assistant. MA streams from Navidrome to the Sonos in the kitchen.

The integration is bidirectional — HA shows what's playing on each speaker, MA can be controlled from HA automations.

---

**Tweet 12:**
HA updates monthly, sometimes breaking integrations.

My workflow:
1. Update testing instance (8124)
2. Check all automations and integrations still work
3. Update production (8123) if everything's fine
4. If something breaks on testing: wait for a patch or fix manually

Running two instances costs almost nothing extra. The peace of mind is worth it.

---

**Tweet 13:**
Next week: Nextcloud.

Your own Google Drive — but also your calendar, your contacts, your family photo album, and the CalDAV source that powers HA's event display.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** My home automation runs locally. No cloud. No subscription. No outage.

Last year during a regional internet outage, a neighbor mentioned her smart home was completely unusable. Lights stuck. Thermostat unresponsive. Her devices couldn't reach their cloud servers.

My house ran normally. Lights responded. Automations fired. The lock worked.

The difference: my automation platform runs on a computer in my house, not in someone else's data center.

---

**What Home Assistant does**

Home Assistant is open-source home automation software that runs on your own hardware. It integrates with thousands of devices — lights, thermostats, locks, speakers, cameras, sensors — and lets you build automations that connect them.

The critical feature for reliability: automations run locally. When you press a button on your dashboard, HA sends the command directly to the device on your local network. No internet required. No cloud server in the loop. No added latency.

This is different from most commercial smart home platforms, which route every command through their servers. That architecture adds latency, creates a privacy concern, and creates a single point of failure.

---

**Why I moved off SQLite immediately**

Home Assistant ships with SQLite as its database. It records every sensor value, every device state change, every automation trigger. In a house with dozens of sensors, that's thousands of writes per hour.

SQLite is a single file on disk. It handles one writer at a time. As it grows, queries slow down. Recovery from a corruption event is painful — the file can't be repaired, only restored from backup.

I moved to PostgreSQL on the first day. HA has built-in support for it via one configuration line pointing to the database URL. PostgreSQL handles concurrent writes cleanly, implements automatic data retention policies properly, and gives me a database I can query directly when debugging.

The SQLite file HA ships with still exists — it just sits there unused. HA ignores it once you configure the PostgreSQL recorder.

---

**Two instances: testing and production**

Home Assistant releases updates almost every month. Some updates break integrations or change behavior in ways that affect my automations.

I run two instances: one on port 8123 (what the family uses), one on port 8124 (my testing environment). Both share the same PostgreSQL server but use separate databases.

When HA releases an update: I update the testing instance first. I check that automations work, integrations load correctly, and the dashboard displays properly. If everything's fine, I update production. If something breaks, I wait for a patch.

The family has never seen a broken dashboard because of an update I applied carelessly.

---

**Host networking is not optional**

HA runs in Docker with `network_mode: host`. This is required, not optional.

Most devices on a home network announce themselves using broadcast protocols — mDNS, Zeroconf, SSDP. Sonos speakers, Lutron hubs, Chromecast devices, Philips Hue bridges — they all use these protocols.

When Docker containers run in the default bridge network, they're isolated from broadcast traffic. HA can't discover devices that announce themselves this way. They simply don't appear in the integrations list.

Host networking gives HA direct access to all network interfaces. It can hear broadcasts. Devices are discovered automatically.

---

**The calendar integration**

One integration I use constantly: CalDAV to Nextcloud.

HA reads our family calendar from Nextcloud and displays upcoming events on the home dashboard. When my wife adds a dinner reservation in Nextcloud's calendar app, it shows up on the living room dashboard automatically.

The setup is one configuration block pointing at Nextcloud's CalDAV endpoint. The tricky part: because HA runs in host network mode, it can't resolve Docker container hostnames. I point it at the server's LAN IP and Nextcloud's exposed port — not the container name.

---

**What runs on top of HA**

Home Assistant is the platform. What I've built on top of it:

- Lutron Caseta light control (dining room, kitchen, living room)
- Sonos multi-room audio via Music Assistant
- Ecobee thermostat automation
- Family presence detection
- Calendar event display
- Voice control via Alexa Media Player integration

Most of these work locally, with no cloud dependency. A few (Ecobee, Alexa) require their cloud for some features — but the local layer still works if their servers are down.

---

Next week: Nextcloud. Your own Google Drive — but also calendar sync, contact sync, and the shared family folder that keeps photos, documents, and everything else in one place under your control.

What home automation do you wish you had that commercial platforms don't make easy?

---

## Visuals Needed

1. **HA architecture diagram** — HA container (host network) connecting to: local devices (mDNS/LAN), PostgreSQL, Nextcloud CalDAV, Music Assistant, Alexa
2. **Two-instance diagram** — prod (8123) + test (8124) sharing same PostgreSQL server, separate databases
3. **Tablet dashboard screenshot** — the Lovelace sections view (sanitized, no personal data)
4. **Automation flow** — simple presence + time automation as a visual flowchart
