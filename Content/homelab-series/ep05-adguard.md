# Episode 05 — AdGuard Home

## My Notes

AdGuard Home is the DNS server for my entire network. Every device — phone, laptop, TV, smart bulb — sends its DNS queries through it. This gives me two superpowers: network-level ad blocking and local domain resolution.

**DNS in plain language:** when you type `google.com`, your device asks a DNS server "what IP is that?" The DNS server answers with `142.250.80.46`. Your device then connects to that IP. AdGuard sits in the middle of that process for every device on the network.

**Ad blocking via DNS:** advertisers and trackers use specific domain names (e.g., `ads.doubleclick.net`). AdGuard has blocklists — millions of known ad/tracker domains — and answers their DNS queries with "doesn't exist" instead of the real IP. The ad never loads. This works for every app on every device, not just browsers. No need to install anything on each device.

**Local DNS (split-horizon):** this is the less obvious but equally important use. I tell AdGuard: "`casamatamoros.duckdns.org` → `192.168.1.200`". So when any device on my network looks up that domain, AdGuard returns my local server IP instead of the public IP. This is what makes `https://casamatamoros.duckdns.org:4433` work from inside the house — it resolves locally, goes directly to the server, no hairpin through the internet.

**How devices use it:** AdGuard runs in Docker host mode (it needs raw access to port 53). My router's DHCP is configured to hand out `192.168.1.200` as the DNS server for every device. Devices don't need any configuration — they just use whatever the router tells them.

**The lesson I learned the hard way:** never configure a secondary DNS (like 1.1.1.1) as a fallback. When the device falls back to 1.1.1.1, it gets the public IP for `casamatamoros.duckdns.org` (the router's WAN IP, not the server). Ports aren't forwarded from outside → connection fails. This confused me for a long time. One DNS, no fallback.

**Second lesson: never use sed on AdGuardHome.yaml.** I tried to add a DNS rewrite by editing the YAML file directly with sed. It corrupted the YAML structure. AdGuard refused to start. Now I use the REST API to add rewrites programmatically — it's cleaner and AdGuard validates the input before writing the config.

**Upstream DNS:** AdGuard itself uses 8.8.8.8 and 1.1.1.1 as its upstream resolvers. So it can answer every DNS query — local ones from the rewrite rules, internet ones from the upstream. Devices get everything from one place.

---

## Twitter Thread

**Tweet 1 (hook):**
Every device on my network — phones, laptops, TVs, smart bulbs — has ads blocked.

No extensions. No VPN. No configuration on any individual device.

One service handles it all at the DNS level. Here's how it works. 🧵

(Episode 6 of my home server series)

---

**Tweet 2:**
Quick DNS primer.

When you type `google.com`, your device doesn't know where to connect. It asks a DNS server: "what's the IP for google.com?"

The DNS server answers. Your device connects to the IP.

This lookup happens for every website, every app, every API call. Hundreds of times per day per device.

---

**Tweet 3:**
AdGuard Home is a DNS server that runs on my home server.

Every device on my network uses it as their DNS resolver.

When a device asks "what's the IP for ads.doubleclick.net?" — AdGuard checks its blocklist and says: that domain doesn't exist.

The ad never loads. No IP, no connection.

---

**Tweet 4:**
This is fundamentally different from a browser extension.

A browser extension only blocks ads in that browser.

DNS blocking works for:
- Every browser
- Every app
- Every smart TV
- Every IoT device

You block it once at the DNS level. Done everywhere.

---

**Tweet 5:**
I use three blocklists:

- AdGuard DNS filter (300K+ domains)
- EasyList (the original ad blocker list)
- Steven Black's Hosts (malware + ads)

Combined: ~162,000 rules active.

You add a URL in the AdGuard UI and it updates automatically. Takes 30 seconds to set up.

---

**Tweet 6:**
The second feature is the one most people don't know about: DNS rewrites.

I tell AdGuard:
```
casamatamoros.duckdns.org → 192.168.1.200
```

Now every device on my network that looks up that domain gets the local server IP — not the public IP.

This is called split-horizon DNS.

---

**Tweet 7:**
Why split-horizon DNS matters.

My Immich is at `https://casamatamoros.duckdns.org:4433`.

Without the rewrite: device asks public DNS → gets my router's WAN IP → tries to connect from outside → might fail, definitely slower.

With the rewrite: device asks AdGuard → gets 192.168.1.200 → goes directly to server → fast, reliable.

---

**Tweet 8:**
Setup in the AdGuard UI:

Filters → DNS rewrites → Add rewrite
Domain: `casamatamoros.duckdns.org`
Answer: `192.168.1.200`

That's it. Every device on the network now resolves that domain to the local IP automatically.

I use a wildcard: `*.casamatamoros.duckdns.org` covers all subdomains at once.

---

**Tweet 9:**
How devices use AdGuard automatically.

AdGuard runs in Docker with `network_mode: host` (it needs direct access to port 53).

My router's DHCP hands out `192.168.1.200` as the DNS server for every device.

Devices ask their DNS server. The router told them it's 192.168.1.200. AdGuard answers.

No configuration on any individual device.

---

**Tweet 10:**
The mistake that cost me hours.

My Mac had a secondary DNS: 1.1.1.1.

Normally: Mac asks AdGuard (192.168.1.200) → gets local IP → connects fine.
Sometimes: Mac fell back to 1.1.1.1 → got public router IP → ports aren't forwarded → connection failed.

Same device. Same network. Intermittent failures. Took me forever to diagnose.

Fix: one DNS only. No secondary. AdGuard uses 8.8.8.8 and 1.1.1.1 upstream — it answers everything.

---

**Tweet 11:**
What AdGuard's dashboard shows me:

- Queries per day (mine: ~15,000)
- Block rate (~25%)
- Which device made which query
- Which domains are being blocked

I can see when a family member's phone starts querying a sketchy domain. I can temporarily whitelist something I want to test. Full visibility.

---

**Tweet 12:**
AdGuard Home vs. Pi-hole:

Both work. AdGuard has a cleaner interface and handles DNS rewrites more elegantly. Pi-hole has a larger community.

I chose AdGuard. Either is fine.

The important thing: run one of them. Network-level DNS filtering on your own hardware, for every device, is worth the 30 minutes of setup.

---

**Tweet 13:**
Next week: WireGuard VPN.

How I access my home server from anywhere — without exposing any ports to the internet.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** Every device in my house has ads blocked. I configured nothing on any of them.

My parents visited last month. They were using my WiFi. At some point my dad mentioned the internet felt faster.

He wasn't imagining it. The ads weren't loading — so pages rendered faster. But I didn't install anything on his phone. He didn't change any settings. It just worked.

This is what network-level DNS blocking does. One service on my server. Every device benefits automatically.

---

**How DNS works (briefly)**

When you type a website address, your device doesn't know where to connect. It asks a DNS resolver: "what's the IP address for this domain?" The resolver answers, and your device connects to that IP.

This lookup happens for every website, every app, every background service. Hundreds of times per day per device.

Most people use their ISP's DNS resolver, or 1.1.1.1, or 8.8.8.8. They send every query to a third party and get back the IP. Simple, but with no filtering.

AdGuard Home is a DNS resolver that runs on my server. Every device on my network uses it. And before it answers a query, it checks a blocklist.

---

**Blocking at the DNS level**

Advertisers and trackers use specific domain names. `ads.doubleclick.net`. `pixel.facebook.com`. `analytics.google.com`. When an app or website tries to load something from these domains, it does a DNS lookup first.

AdGuard checks the lookup against blocklists — curated lists of millions of known ad, tracker, and malware domains. If the domain is on a list, AdGuard returns "that domain doesn't exist." No IP, no connection. The ad never loads.

I have three blocklists active. Combined, they cover about 162,000 domains. They update automatically.

The important difference from a browser extension: this works for every app, every browser, every device. Smart TVs. IoT gadgets. Gaming consoles. Apps on phones. Anything that does a DNS lookup — which is everything — gets filtered.

---

**Split-horizon DNS: the less obvious superpower**

The ad blocking is the feature everyone knows. The DNS rewrite feature is the one that makes my home server actually usable.

Here's the problem: my services are available at `casamatamoros.duckdns.org`. Externally, that domain points to my home router's public IP. From inside my house, when a device asks for that address, it gets the public IP — and then has to hairpin back through the router to reach the server sitting two rooms away.

With AdGuard's DNS rewrite feature, I tell it: "when any device on my network asks for `casamatamoros.duckdns.org`, return `192.168.1.200` instead."

Now every device goes directly to the server. No hairpin. No depending on whether the router handles NAT loopback correctly. Just a direct local connection to the local machine.

This is called split-horizon DNS — the same domain resolves differently depending on whether you're inside or outside the network.

---

**How every device gets it automatically**

AdGuard runs in Docker on my server at `192.168.1.200`. The router's DHCP server is configured to hand out `192.168.1.200` as the DNS server for every device it assigns an IP to.

That's the entire setup. Devices connect to WiFi. The router tells them their DNS server is my machine. They start sending queries. AdGuard answers.

No configuration on phones, laptops, TVs, or anything else. It just works.

---

**The mistake that confused me for hours**

At one point, my Mac had two DNS servers configured: `192.168.1.200` (AdGuard) as primary and `1.1.1.1` (Cloudflare) as secondary.

The idea was: if AdGuard goes down, fall back to public DNS.

The problem: macOS sometimes falls back to the secondary even when the primary is available. When it did, `casamatamoros.duckdns.org` resolved to my router's public IP. My ports aren't forwarded to the internet. Connection failed.

Same device. Same network. Intermittent, confusing failures.

The fix: one DNS server only. `192.168.1.200`. No secondary. AdGuard is configured to use 8.8.8.8 and 1.1.1.1 as its own upstream resolvers, so it can answer every external query. Devices get everything from one place, with consistent results.

---

**What I see in the dashboard**

AdGuard has a web interface that shows everything in real time: total queries, block rate, which device made which request, which domains are being blocked.

On a typical day: ~15,000 DNS queries across the household, about 25% blocked.

When something breaks, the query log is often the first place I look. If a device suddenly can't connect to something, I can check whether AdGuard is blocking it and whitelist it in two clicks.

---

Next week: WireGuard VPN. How I access all of this from anywhere in the world — without a single port exposed to the internet.

What would you be most interested in blocking at the DNS level — ads, trackers, something else?

---

## Visuals Needed

1. **DNS flow diagram** — device → AdGuard → blocklist check → either "NXDOMAIN" (blocked) or upstream DNS (allowed)
2. **Split-horizon diagram** — same domain, inside network resolves to 192.168.1.200, outside resolves to public IP
3. **AdGuard dashboard screenshot** — the query stats overview (sanitized)
4. **Blocklist setup screenshot** — the Filters → DNS Blocklists page showing the three lists
