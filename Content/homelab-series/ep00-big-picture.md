# Episode 00 — The Big Picture

## My Notes

My home server is a single machine in my house that replaced:
- Google Photos (Immich)
- Google Drive (Nextcloud)
- Spotify (Navidrome + Music Assistant)
- Netflix (Jellyfin)
- 1Password (Vaultwarden)
- Google Calendar & Contacts (Nextcloud)
- Smart home hub (Home Assistant)

It runs 24/7, costs about $30/year in electricity, and everything is under my control. My family's data never leaves the house unless I choose to back it up offsite.

The key insight: these aren't separate apps that happen to coexist. They talk to each other. Home Assistant reads my Nextcloud calendar to show family events on the dashboard. Music Assistant plays Navidrome music to every speaker in the house. The homepage pulls live status from all services and shows it in one place.

The other key insight: running this doesn't require being a Linux expert. It requires being comfortable reading documentation and following instructions. I built this with no sysadmin background.

**How it connects to the rest of the series:**
This is the roadmap. Every future episode is one layer of this diagram explained in depth.

---

## Twitter Thread

**Tweet 1 (hook):**
I replaced Google Photos, Google Drive, Spotify, Netflix, and my password manager with a computer in my closet.

It costs $0/month after hardware.

Here's what I built and why — and how you can do it too. 🧵

---

**Tweet 2:**
The machine is a used desktop PC I bought for ~$350.

Inside:
- Intel i5-10600K (6 cores)
- 16GB RAM
- 500GB SSD
- 2× 4TB hard drives

It runs 24/7 and draws about 40W. That's less than a light bulb.

---

**Tweet 3:**
On that machine, I run 15+ services — each in its own isolated container.

A container is like a separate mini-computer for each app. If one crashes, the others keep running.

Docker makes this possible. More on that in a future episode.

---

**Tweet 4:**
Here's what's running:

📸 Immich → my own Google Photos
☁️ Nextcloud → my own Google Drive
🎵 Navidrome → my own Spotify (local library)
🎬 Jellyfin → my own Netflix
🔐 Vaultwarden → my own 1Password
🏠 Home Assistant → smart home automation

---

**Tweet 5:**
But these aren't just isolated apps.

They talk to each other.

Home Assistant reads my Nextcloud calendar → shows family events on our home dashboard.

Music Assistant streams Navidrome music → to every speaker in the house simultaneously.

---

**Tweet 6:**
The storage setup is what makes me feel safe.

The two 4TB drives are configured as a ZFS mirror. If one drive fails, zero data loss.

And ZFS automatically checksums every file. Silent corruption — where data rots without anyone noticing — is impossible.

---

**Tweet 7:**
I access everything remotely via WireGuard VPN.

When I'm traveling, I activate a VPN tunnel on my phone. My phone thinks it's on my home network. Everything works exactly the same.

No port forwarding. No exposing services to the internet. Much safer.

---

**Tweet 8:**
DNS filtering runs on the same machine.

AdGuard Home blocks ads and tracking at the network level — before they reach any device.

It also handles "local DNS": my family types nextcloud.home instead of 192.168.1.200:8090.

---

**Tweet 9:**
There's a custom homepage that pulls live status from all services.

Weather, family events from the calendar, stock ticker, which services are running, storage usage, recent backups.

One URL. Everything you need to know about the house.

---

**Tweet 10:**
HTTPS everywhere. Even on the local network.

A reverse proxy (nginx) sits in front of every service. It handles TLS certificates so the browser never shows a security warning.

Nextcloud at https://nextcloud.home. Passwords at https://vault.casamatamoros.duckdns.org.

---

**Tweet 11:**
The whole thing runs on Ubuntu Server.

No desktop, no monitor plugged in. I manage it entirely over SSH from my Mac or iPhone.

If I mess something up badly enough, I can restore from a ZFS snapshot taken 15 minutes ago.

---

**Tweet 12:**
What does it cost?

Hardware: ~$350 (used PC) + ~$60 (2 used 4TB drives)
Electricity: ~$30/year
DuckDNS domain: free
SSL certificates: free (ZeroSSL)
Software: all open source

Compare to: $10/mo Photos + $10/mo Drive + $10/mo Spotify + $16/mo Netflix + $3/mo 1Password = **$588/year.**

---

**Tweet 13:**
Over the next 15 weeks I'm going to break down every piece of this setup.

Starting from hardware selection. Going through OS, Docker, storage, DNS, VPN, and every service.

Each post is one layer. By the end you'll have the full picture.

Follow if you want to build something like this. 👇

Next week: hardware — what to buy and why.

---

## LinkedIn Post

**Title:** I replaced 5 paid subscriptions with a computer in my closet

Last year I got tired of the math.

$10/month for Google Photos. $10 for Google Drive. $10 for Spotify. $16 for Netflix. $3 for 1Password.

Over $600/year storing my family's data on someone else's computer — one that can change terms, shut down, or get acquired without my consent.

So I built my own.

---

A used desktop PC. Intel i5, 16GB RAM, a 500GB SSD, two 4TB drives. About $450 total.

On it, I run 15 services:

📸 Immich — Google Photos replacement, with facial recognition
☁️ Nextcloud — Google Drive + calendar and contact sync to all phones
🔐 Vaultwarden — 1Password replacement, works with the Bitwarden app
🎵 Navidrome + Music Assistant — streams my music library to every speaker
🎬 Jellyfin — movies and TV I own
🏠 Home Assistant — lights, locks, thermostat, all automated
🛡️ AdGuard — ad blocking for every device on the network, no extensions needed
🔒 WireGuard — VPN to reach everything securely when I'm away

---

What I didn't expect: they talk to each other.

Home Assistant reads the family calendar from Nextcloud. My wife adds a dinner reservation — it shows on the home dashboard automatically. One tap streams music to every speaker in the house simultaneously.

The two 4TB drives run as a ZFS mirror. If one fails, nothing is lost. ZFS checksums every file — silent corruption is impossible.

---

I'm not a sysadmin. I'm an electrician who installs smart home systems for clients.

Setting this up took time. There were evenings where nothing worked. I learned what "double NAT" means the hard way.

But it made me better at my job. And I built something I actually understand. My data. My rules.

---

Over the next 15 weeks I'm documenting every piece of this — hardware, OS, Docker, ZFS, DNS, VPN, SSL, and every service. One layer per week.

Next week: hardware. What to buy and why.

What question about home servers have you never gotten a clear answer on?

#homelab #selfhosted #docker #linux #homeserver #sysadmin

---

## Visuals Needed

1. **Architecture diagram** — full stack overview showing:
   - Hardware layer (SSD + ZFS mirror)
   - Docker containers layer (all 15 services)
   - Network layer (AdGuard → nginx → WireGuard)
   - User access layer (local via .home domains, remote via VPN + DuckDNS)
   
2. **Cost comparison graphic** — monthly subscriptions vs. one-time hardware cost with payback timeline

3. **Photo of the actual server** (optional but high engagement on LinkedIn)
