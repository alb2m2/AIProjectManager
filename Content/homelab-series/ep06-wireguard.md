# Episode 06 — WireGuard VPN

## My Notes

WireGuard is how I access my home server from anywhere. When I'm at a coffee shop, on a plane, or in another country, I activate the VPN tunnel on my phone and my phone thinks it's sitting on my home network. All DNS goes through AdGuard. All services are reachable at their local IPs and domain names.

**Why VPN instead of port forwarding:**
Port forwarding exposes individual ports to the internet. `0.0.0.0:8123` → your Home Assistant. Anyone on the internet can probe it, try default passwords, look for vulnerabilities. It's a target.

WireGuard is different. The only port exposed to the internet is `51820/udp`. It doesn't respond to anything unless the connecting device has the correct cryptographic key. It's invisible to anyone without the key — port scanners see nothing.

**The double NAT nightmare:**
My Gupta client had AT&T modem + Eero router. Two NAT layers. Port forwarding on the Eero worked internally but the AT&T modem blocked everything before it arrived. Wasted hours. Fix: AT&T modem in IP Passthrough mode (basically bridge mode) so the Eero becomes the edge device.

**iOS NAT64:**
AT&T mobile uses IPv6-only networks. When iOS connects via cellular to a WireGuard endpoint with an IPv4 address, the carrier synthesizes an IPv6 address from it (NAT64). This is transparent — it just works. But I discovered it when debugging connection issues and seeing a strange IPv6 address in the peer stats.

**wg-easy:** I don't run WireGuard directly — I use `wg-easy`, a Docker container that adds a web UI. Peer management (create, revoke, QR codes) happens in a browser instead of editing config files. For a home setup, this is the right call.

**Peer setup for family:**
Each device gets its own peer — `Alberto-iPhone`, `Alberto-Mac`, `Mary-iPhone`, etc. If a device is lost or compromised, I revoke just that peer. The others are unaffected.

**On-Demand on iOS:** I configured WireGuard to activate automatically on cellular and on all WiFi networks except `casamatamoros` (my home network). When I leave the house, VPN turns on automatically. When I get home, it turns off.

**The WG_DEFAULT_DNS gotcha:** `10.8.0.1` (the WireGuard interface IP inside the container) is NOT accessible from host-mode AdGuard. Use `172.18.0.1` (Docker bridge gateway) instead. This routes DNS queries to the host, which is where AdGuard is listening.

---

## Twitter Thread

**Tweet 1 (hook):**
I can access every service on my home server from anywhere in the world.

Home Assistant, Nextcloud, Vaultwarden, Immich — all of it.

Zero ports exposed to the internet. Here's how. 🧵

(Episode 7 of my home server series)

---

**Tweet 2:**
The naive approach: port forwarding.

Open port 8123 on your router → point it at your server → Home Assistant is reachable from outside.

The problem: now your Home Assistant is a public internet endpoint. Anyone can try to log in. Bots will find it within hours. It's a target.

There's a much better way.

---

**Tweet 3:**
WireGuard is a VPN that runs on your home server.

It listens on one UDP port (51820). That's the only thing exposed to the internet.

But here's the key: it doesn't respond to anyone without the right cryptographic key. Port scanners see nothing. Bots get nothing.

Your network becomes invisible.

---

**Tweet 4:**
How it works:

Your phone has a WireGuard config with your server's public key.
Your server has a WireGuard config with your phone's public key.

When your phone connects, it proves it has the right key. The server proves the same back. An encrypted tunnel forms.

After that: your phone is virtually on your home network.

---

**Tweet 5:**
I use wg-easy — a Docker container that wraps WireGuard with a web UI.

```yaml
wg-easy:
  image: ghcr.io/wg-easy/wg-easy
  environment:
    - WG_HOST=casamatamoros.duckdns.org
    - WG_DEFAULT_DNS=172.18.0.1
  ports:
    - "51820:51820/udp"
    - "51821:51821/tcp"
```

Port 51820: WireGuard tunnel. Port 51821: web UI (local only).

---

**Tweet 6:**
Creating a peer takes 30 seconds.

Open wg-easy at `http://[SERVER_IP]:51821`
Click "New Client"
Name it (e.g. "Alberto-iPhone")
Scan the QR code in the WireGuard iOS app

Done. The phone now has a peer config. My server has its public key.

---

**Tweet 7:**
Each device gets its own peer.

Alberto-iPhone, Alberto-Mac, Mary-iPhone — separate configs, separate keys.

If a device is lost: I revoke just that peer in wg-easy.
The other devices keep working without any changes.

This is why you never share one peer config across multiple devices.

---

**Tweet 8:**
Once connected via VPN, everything works as if I'm home.

My phone resolves `casamatamoros.duckdns.org` → AdGuard returns `192.168.1.200` → connects directly to server.

No different URLs for remote vs. local. No "external access" mode. One address works everywhere.

---

**Tweet 9:**
On iOS, I set WireGuard to "On-Demand":

Activate on: every WiFi network except "casamatamoros"
Activate on: cellular (always)

When I leave the house → VPN turns on automatically.
When I get home → VPN turns off automatically.

I never think about it.

---

**Tweet 10:**
A gotcha I hit: double NAT.

AT&T Fiber gives you a modem/gateway AND you have a mesh router (Eero). Your Eero forwards port 51820 to the server. But the AT&T gateway is also doing NAT — traffic never reaches the Eero.

The symptom: WireGuard shows 0 bytes received. tcpdump sees nothing. Port forwarding looks correct from inside. But the modem blocked it before it arrived.

Fix: AT&T gateway → Firewall → IP Passthrough → set Eero as the default server. Internet cuts for ~2 minutes, then everything works.

---

**Tweet 11:**
Another gotcha: DNS inside the tunnel.

WireGuard peer configs include a DNS server. I set it to `172.18.0.1` — the Docker bridge gateway IP, which routes to AdGuard on the host.

Do NOT use the WireGuard interface IP (`10.8.0.1`). That IP is inside the container's network namespace. Port 53 on `10.8.0.1` is CLOSED. AdGuard (running in host mode) has no idea that port exists there.

I verified with `nc -zu 172.18.0.1 53` from the server before trusting it. Cost me hours before I understood why.

---

**Tweet 11b:**
Bonus: if you're on AT&T Mobility, you'll see a strange IPv6 address in your WireGuard peer stats instead of your phone's IPv4.

That's normal. AT&T cellular uses IPv6-only with NAT64. The carrier synthesizes an IPv6 address from your server's IPv4. The tunnel still works.

I spent time debugging this "problem" before realizing it wasn't a problem.

---

**Tweet 12:**
The practical result:

I'm at a coffee shop. Activate VPN. My phone is on my home network.
AdGuard blocks ads. My local domains resolve. Vaultwarden, Immich, HA — all reachable.

I close the VPN. I'm back on the coffee shop network. Nothing on the internet knows my server exists.

---

**Tweet 13:**
Next week: nginx and SSL certificates.

How every service gets HTTPS — even on the local network — and why you never see a browser security warning.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** Zero ports exposed to the internet. Here's how I access my home server from anywhere.

When I explain my home server setup to people, the first question is usually: "how do you access it when you're not home?"

The second question, when I explain I use VPN, is usually: "isn't that complicated?"

No. And the security tradeoff is so lopsided in favor of VPN that port forwarding shouldn't even be the default recommendation for home servers.

Let me explain both.

---

**The port forwarding approach (and why I don't use it)**

Port forwarding is the simple version: you open a port on your router and point it at your server. Home Assistant on port 8123? Open port 8123. Now you can reach it from anywhere.

The problem is that "anywhere" includes everywhere. The moment you open a port to the internet, it's visible to the entire internet. Automated scanners will find it within hours. They'll try known default passwords. They'll probe for CVEs in whatever service is running on that port.

You're now maintaining a publicly accessible endpoint and hoping your security is good enough. For a service running on your home network, that's an uncomfortable bet.

---

**How WireGuard is different**

WireGuard is a VPN — but more specifically, it's a VPN built on a completely different security model than traditional VPNs.

It exposes one UDP port (51820). That's the only thing visible to the internet.

Here's the critical part: WireGuard doesn't respond to connection attempts from unknown sources. If you don't have the correct cryptographic key pair, the server doesn't acknowledge your existence. Port scanners see an open UDP port that returns nothing. Bots get nothing to interact with.

The authentication isn't a password. It's a public/private key pair — mathematically impossible to guess, not subject to brute force in any practical timeframe.

---

**What happens when I connect**

I open the WireGuard app on my phone and activate the tunnel. My phone establishes a cryptographic handshake with my server. An encrypted tunnel forms.

From that point, my phone is virtually on my home network. It has a `10.8.0.x` IP address that my server recognizes as a local device. DNS queries go through AdGuard on my server — so local domains resolve, ads are blocked. Services are reachable at the same addresses I use at home.

There's no difference between being physically in my house and being connected via VPN from another country. The same URL works. The same credentials work. Everything behaves identically.

---

**One peer per device**

I use wg-easy — a Docker container that adds a web interface to WireGuard. Creating a new device ("peer") takes about 30 seconds: type a name, scan the QR code in the WireGuard app.

Each device gets its own peer configuration — Alberto's iPhone, Alberto's Mac, my wife's phone, and so on. Each has its own cryptographic key pair.

If a device is lost or compromised, I revoke that peer from the web interface. The other devices continue working with no changes. One key compromise can't affect other devices because they don't share keys.

---

**On-Demand activation**

On iOS, WireGuard supports "On-Demand" rules — logic that automatically activates or deactivates the tunnel based on network conditions.

My rules: activate on cellular (always), activate on WiFi networks I don't recognize, deactivate on my home WiFi.

When I leave the house, the VPN turns on. When I get home, it turns off. I never manually toggle it.

---

**Two gotchas worth knowing**

The first: double NAT. Some ISPs put a modem/router combo in front of your home router. Your router correctly forwards port 51820, but the ISP modem is also doing NAT and drops the packets before they reach your router. If WireGuard won't connect from outside and the config looks right, investigate whether your ISP modem is the outer device. The fix: put the ISP modem in IP passthrough mode (sometimes called bridge mode) so your router becomes the actual edge device.

The second: DNS inside the tunnel. WireGuard peer configs specify a DNS server. I point mine at AdGuard — but the IP that works is `172.18.0.1` (the Docker bridge gateway), not `10.8.0.1` (the WireGuard interface IP inside the container). AdGuard runs in Docker's host network mode; it listens on the host, not inside the container. Getting this wrong means VPN connects but local domain names don't resolve.

---

**The result**

My server has one UDP port open to the internet. Everything else is unreachable from outside my network.

I access it from anywhere via a VPN tunnel that activates automatically when I leave home. My family does the same without thinking about it.

The server is invisible to the internet. For a machine sitting in my house running my family's data, that's exactly what I want.

---

Next week: nginx and SSL certificates. How every service in this setup gets HTTPS — including on the local network — and why browsers never show a security warning.

Have you ever set up VPN access to your own network? What made it easier or harder than expected?

---

## Visuals Needed

1. **Port forwarding vs. WireGuard comparison** — split: left side shows open ports exposed to internet scanners/bots, right side shows WireGuard's single silent UDP port
2. **Peer architecture diagram** — server with public key ↔ phone/laptop with matching key pairs, encrypted tunnel
3. **On-Demand rules screenshot** — iOS WireGuard app showing the On-Demand configuration
4. **Double NAT diagram** — ISP modem → Eero router → server, showing where the port forward breaks and how IP passthrough fixes it
