# Episode 02 — Ubuntu Server

## My Notes

Ubuntu Server 24.04.4 LTS is the OS running under everything. No graphical interface — just a terminal. I SSH into it from my Mac or iPhone and that's how I manage the server for its entire life. The machine is named `hmatamoros`. The monitor has been disconnected for months.

**Key things I set up on the OS level:**
- Static IP at `192.168.1.200` — if this changes, everything breaks. WireGuard peer configs, AdGuard DNS rewrites, every service that references this machine. Static IP is non-negotiable and the very first thing to configure.
- SSH with key authentication — no password login. My alias is `matamoros-local` in `~/.ssh/config`. One word connects me.
- UFW firewall — started with 3 ports (SSH, HTTP, HTTPS). Today I have 25+ ports open, each added deliberately as I added each service.
- HWE kernel — the default Ubuntu 24.04 kernel (6.8) does NOT support AMD RDNA4. I had to install kernel 6.17 from the Hardware Enablement stack and add `amdgpu.dc=0` to GRUB. This is the GPU story I promised in ep01.
- No GUI packages — the Desktop edition ate 1GB of RAM doing nothing. Reinstalled with Server.

**What I got wrong initially:** I started with Ubuntu Desktop because it felt less scary. It wasted ~1GB of RAM on a graphical interface I never used. Reinstalled with Server edition and never looked back.

**Connection to ep03 (Docker):** once the OS is up and SSH works, everything else runs inside Docker containers. The OS is just the foundation — you barely touch it again.

---

## Twitter Thread

**Tweet 1 (hook):**
My home server has been running for months without a monitor, keyboard, or mouse plugged in.

I manage it from my phone when I'm traveling. From my laptop when I'm home.

Last episode I mentioned my GPU caused a kernel crisis. Here's the full story — and how to set up Ubuntu Server so you never need to be physically present again. 🧵

(Episode 3 of my home server series)

---

**Tweet 2:**
First mistake I made: Ubuntu Desktop.

It felt less intimidating. I'd have a graphical interface if I got stuck.

What I didn't realize: the desktop environment was eating ~1GB of RAM at idle. RAM I needed for 20+ services.

I reinstalled with Ubuntu Server two days later. Never looked back.

---

**Tweet 3:**
Ubuntu Server installs into a terminal. No display manager. No window system. No file browser.

It boots, shows a login prompt, and waits.

That's exactly right. Everything you'll run lives in Docker — there's nothing a GUI could help you with anyway.

---

**Tweet 4:**
The first thing to configure: static IP.

I set mine to `192.168.1.200`. The server is named `hmatamoros`.

Why it matters: WireGuard, AdGuard DNS, every service that references this machine will use this IP. If it changes, things break in confusing ways.

```yaml
# /etc/netplan/00-installer-config.yaml
network:
  ethernets:
    eno1:
      addresses: [192.168.1.200/24]
      routes:
        - to: default
          via: 192.168.1.1
```

---

**Tweet 5:**
SSH key authentication. No passwords.

Generate a key pair on your Mac:
```bash
ssh-keygen -t ed25519
```

Copy it to the server:
```bash
ssh-copy-id amatamoros@192.168.1.200
```

Then disable password login in `/etc/ssh/sshd_config`:
```
PasswordAuthentication no
```

Now no key file = no entry. Even if someone's on your network.

---

**Tweet 6:**
Create an SSH alias. This is the quality-of-life change that pays off every single day.

Edit `~/.ssh/config` on your Mac:
```
Host matamoros-local
  HostName 192.168.1.200
  User amatamoros
  IdentityFile ~/.ssh/id_ed25519
```

Now `ssh matamoros-local` connects in under a second.

My iPhone uses the same key via Termius. Exact same alias.

---

**Tweet 7:**
The firewall — UFW.

Block everything by default. Open only what you need:
```bash
sudo ufw allow 22/tcp     # SSH — open this FIRST, always
sudo ufw allow 80/tcp     # HTTP
sudo ufw allow 443/tcp    # HTTPS
sudo ufw enable
```

I started with 3 ports. I now have 25+ open — each one added deliberately, the day I added that service.

Nothing I didn't choose is accessible.

---

**Tweet 8:**
Update the system before doing anything else.

```bash
sudo apt update && sudo apt upgrade -y
sudo reboot
```

SSH back in after the reboot. If it reconnects, your foundation is solid.

---

**Tweet 9:**
Now — the GPU story I promised.

I have an AMD RDNA4 card. I installed Ubuntu 24.04, updated everything, rebooted.

Kernel panic. Black screen. The machine wouldn't stay up.

---

**Tweet 10:**
The problem: Ubuntu 24.04 ships with kernel 6.8. AMD RDNA4 requires 6.17+.

The fix: the Hardware Enablement (HWE) kernel stack.

```bash
sudo apt install linux-generic-hwe-24.04
sudo reboot
```

Then I added one more thing to GRUB to prevent crashes:
```
GRUB_CMDLINE_LINUX="amdgpu.dc=0"
```

None of this was in the official docs. I found it the hard way.

---

**Tweet 11:**
Lesson: before you buy hardware, check kernel support.

AMD RDNA4 (GFX12, VCN v5.0) is too new for standard kernels as of mid-2025.

If your GPU or NIC is from the last 1–2 years: check what kernel version added support for it. The HWE kernel buys you time.

---

**Tweet 12:**
What I connect from now:

From my Mac at home: `ssh matamoros-local`
From my iPhone (Termius): same key, same alias
From anywhere with VPN: same command

The server has no monitor. It hasn't had one plugged in since setup. I've never needed it.

---

**Tweet 13:**
Next week: Docker.

Why every service runs in its own container. How `docker compose up -d` starts my entire stack with one command.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** My server has no monitor. Here's how I set it up that way — and the kernel crisis in between.

When I tell people I manage my home server from my phone while traveling, they usually ask what remote desktop software I use.

None. I use a terminal.

Ubuntu Server has no graphical interface. The monitor has been unplugged for months. When I need to manage something, I open a terminal on my Mac or on my iPhone and type commands. That's it.

This sounds more intimidating than it is. And there was one unexpected detour along the way — the GPU I mentioned last week.

---

**The first mistake: Ubuntu Desktop**

Ubuntu comes in two flavors: Desktop (with a graphical interface) and Server (terminal only).

I started with Desktop because it felt less scary. If something went wrong, I'd have a graphical fallback.

What I didn't account for: the desktop environment — the display manager, the window system, the file manager, the background services that exist just to manage the graphical interface — consumed about 1GB of RAM at idle. RAM I needed for 20+ services.

I reinstalled with Server edition two days later. If you're starting now: skip this step. Always choose Server.

Server boots into a prompt. That's all it needs to be.

---

**Static IP: the first thing you configure**

By default, routers assign IPs dynamically via DHCP. That's fine for laptops and phones — their IP doesn't matter to anyone else. For a server, it matters a lot.

WireGuard peer configs reference this IP. AdGuard DNS rewrites point to this IP. Every Docker service, every SSH alias, every nginx config uses this IP. If it changes because the router felt like it, things break in non-obvious ways.

My server lives at `192.168.1.200`. It's named `hmatamoros`. That address hasn't changed since day one.

Ubuntu uses Netplan for network configuration — a YAML file you edit once and apply. The static IP is permanent after that.

---

**SSH key authentication: no passwords, no exceptions**

SSH is the only interface to a machine with no graphical environment. Getting it right matters.

Key authentication works like this: you generate a key pair on your Mac — a private key that never leaves your machine, and a public key you copy to the server. When you connect, your machine proves it has the private key without ever transmitting it. No password. No interception risk.

After setting it up, I disabled password authentication entirely in the SSH configuration. Even if someone's on my local network and knows my username, they can't get in without the key file.

One thing that pays off every single day: an SSH alias. Instead of typing `ssh amatamoros@192.168.1.200`, I type `ssh matamoros-local`. My iPhone uses the same key via the Termius app. Same one-word alias.

---

**The firewall: start narrow, open as you go**

Ubuntu ships with UFW — a firewall that's simple enough to set up in under a minute.

I started with three ports open: 22 (SSH), 80 (HTTP), 443 (HTTPS). I now have 25+ ports open. Each one was added deliberately, the day I added the service that needed it. Nothing I didn't choose is accessible.

The rule I follow and always will: enable UFW before you need it, not after. Getting the habit right from the beginning means you never have a phase where the firewall is an afterthought.

---

**The kernel detour — and why your GPU matters**

Last week I mentioned adding an AMD RDNA4 card with plans for hardware video transcoding. I said there was a surprise. Here it is.

After installing Ubuntu 24.04 and running all updates, I rebooted. The machine panicked. Wouldn't stay up.

The problem: Ubuntu 24.04's default kernel is version 6.8. AMD RDNA4 — GFX12 architecture, VCN v5.0 — requires kernel 6.17+. The standard kernel doesn't know what to do with the hardware.

The fix is the Hardware Enablement (HWE) kernel stack — a package that installs a newer kernel while keeping the Ubuntu 24.04 base:

```bash
sudo apt install linux-generic-hwe-24.04
sudo reboot
```

That solved the panics. I also needed to add one GRUB parameter for stability:

```
GRUB_CMDLINE_LINUX="amdgpu.dc=0"
```

Without it, the AMD display controller causes random instability. None of this was prominently documented. I found the fix by piecing together forum threads.

The broader lesson: if your hardware is from the last 1–2 years, check kernel support before you install Ubuntu. The HWE kernel is one command and keeps you current, but you have to know to reach for it.

---

**What this setup enables**

Once SSH is running, the firewall is configured, and the kernel is stable — you're done with the physical machine.

Unplug the monitor. Unplug the keyboard. Put the server somewhere it won't bother anyone.

Every future operation — installing software, checking logs, restarting services, debugging problems — happens over SSH. From any device. From anywhere with VPN active (that's a future episode).

The server doesn't need you present. It just needs power and a network cable.

---

Next week: Docker. Why every service runs in its own isolated container, and how a single file lets me start my entire 20+ service stack with one command.

What part of the terminal-only setup would you want more detail on?

---

## Visuals Needed

1. **Install flow diagram** — USB → Ubuntu Server installer → static IP → HWE kernel → SSH keys → UFW → done (6-step checklist; HWE kernel step added vs. typical guides)
2. **SSH config file** — the `~/.ssh/config` alias block (`matamoros-local`), styled as a terminal code card
3. **Desktop vs. Server RAM** — before/after: Desktop edition ~1GB idle overhead vs. Server edition lean baseline
4. **Kernel version table** — Ubuntu 24.04 default (6.8, no RDNA4) vs. HWE (6.17+, RDNA4 supported) — the decision that matters if you have recent hardware
