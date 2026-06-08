# Episode 01 — Hardware

## My Notes

My server is an Intel i5-10600K with 16GB RAM and an AMD RDNA4 GPU I added separately and haven't fully put to work yet. The most important hardware decision wasn't the CPU — it was the storage strategy.

**Why two separate storage tiers:**
- The SSD (476GB) is fast but expensive per GB — used for the OS, Docker, and databases that need random I/O (PostgreSQL, SQLite). I partitioned it deliberately: 49GB for the OS root, 403GB for /var where all Docker volumes and databases live.
- The two 4TB HDDs are slow but cheap per GB — used for bulk data (photos, music, movies, Nextcloud files). I bought the same model for both: two WDC WD40EFZZ. ZFS works best when the mirror legs are identical.

ZFS mirrors the two HDDs into a pool I named "tank" — 3.5TB usable. This isn't RAID1 by a different name — ZFS knows if a drive is silently corrupting data before the OS does. Regular RAID doesn't.

**What actually matters for hardware selection:**
- RAM: ZFS needs ~1GB per TB of storage for the ARC cache. With 3.5TB usable, that's several GB just for ZFS. Right now with 20+ services running, I'm at 11GB used out of 16GB, with 1.6GB free and 2GB of swap in use. It works. It's tight. 16GB is the practical minimum.
- CPU: almost anything modern works. Even an old i5 can handle 20+ containers without breaking a sweat.
- GPU: I added an AMD RDNA4 card planning to use it for Jellyfin hardware transcoding. What I didn't expect: RDNA4 is too new for Ubuntu's default kernel. More on that in ep02.
- Power: a server that costs $10/month in electricity but replaces $50/month in subscriptions is a good deal. A power-hungry gaming rig is not.

**What I'd do differently:** I'd add a UPS (uninterruptible power supply) from day one. ZFS is resilient against almost everything except a sudden, unclean shutdown. That's the one scenario that still makes me nervous — and I still don't have one.

**How it connects to the next episode:** the hardware choices flow directly into how Ubuntu Server is installed — which drive gets the OS, partition layout, and a kernel issue with the GPU I did not see coming.

---

## Twitter Thread

**Tweet 1 (hook):**
Most homelab guides start with software.

The most important decision you'll make is actually the hardware — specifically the storage. Get this wrong and you'll spend months wondering why things feel slow or unsafe.

Here's what I chose, why, and one surprise I didn't see coming. 🧵

(Episode 2 of my home server series — see ep1 for the full overview)

---

**Tweet 2:**
My server is a used desktop PC.

Intel i5-10600K (6 cores / 12 threads)
16GB DDR4 RAM
AMD RDNA4 GPU — added separately, for reasons I'll get to

I didn't buy new. A 3-year-old PC on eBay for ~$350. The components are more than capable for this workload.

---

**Tweet 3:**
The storage is where the real decisions are.

Three devices, three completely different jobs:

1. 476GB SSD → OS + Docker + all databases
2. 4TB HDD #1 ↘
                  → ZFS mirror pool "tank" (your actual data)
3. 4TB HDD #2 ↗

Both HDDs are identical models — WDC WD40EFZZ. ZFS works best when mirror legs match.

---

**Tweet 4:**
The SSD handles everything that needs speed.

I partitioned it intentionally:
- 49GB → OS root (Ubuntu lives small)
- 403GB → /var (Docker volumes + all databases)

Why /var? That's where Docker writes everything. Databases — PostgreSQL, SQLite — do thousands of tiny random reads/writes. They need fast storage.

---

**Tweet 5:**
The two HDDs hold the big stuff.

Photos: 18GB
Music: 3.3GB
Media: 45GB (and growing)
Nextcloud files: 1.4GB

These are read sequentially — you open a photo, you stream a video. Spinning drives handle that fine.

The SSD would fill up fast and is overkill for sequential reads.

---

**Tweet 6:**
The two HDDs don't just sit there separately.

They form a ZFS mirror pool I named "tank." Both drives contain identical data at all times.

If one drive fails:
- Nothing is lost
- The system keeps running
- I replace the drive and ZFS rebuilds automatically

3.5TB usable. Currently using 67GB — plenty of room.

---

**Tweet 7:**
Here's why ZFS is better than regular RAID1:

Regular RAID mirrors data, but can't detect silent corruption — when a drive returns wrong data without reporting an error.

ZFS checksums every block. If data doesn't match the checksum, ZFS pulls the good copy from the mirror and heals the block. Automatically. In the background.

You never know it happened. That's the point.

---

**Tweet 8:**
RAM matters more than most guides admit.

Right now, with 20+ services running, my numbers are:
- 16GB total
- 11GB used
- 1.6GB free
- 2GB swap in use

It works. But it's tight. 16GB is the practical minimum for this kind of stack. Don't go lower expecting headroom.

---

**Tweet 9:**
Power consumption is real money.

My server draws about 40W at idle.

40W × 24h × 365 = 350 kWh/year
At $0.12/kWh: ~$42/year

A power-hungry gaming PC at 150W idle costs ~$158/year. That difference buys a new hard drive every 3 years.

Choose hardware that's efficient at idle, not impressive on a benchmark sheet.

---

**Tweet 10:**
The GPU — and the surprise.

I added an AMD RDNA4 card planning to use it for Jellyfin hardware transcoding. Plug it in, done, right?

Wrong. RDNA4 is so new that Ubuntu 24.04's default kernel doesn't support it. I had to install the HWE kernel (6.17+) and add a GRUB parameter just to boot without crashes.

More on that next week.

---

**Tweet 11:**
What I'm still missing: a UPS.

An uninterruptible power supply gives the server a few minutes of battery if the power cuts out.

ZFS handles almost every failure mode. The one I don't love: a sudden, dirty shutdown mid-write.

An $80 UPS removes that risk. It's been on my list since day one. Still there.

---

**Tweet 12:**
What I'd recommend for someone starting today:

- Any used business desktop (Dell OptiPlex, HP EliteDesk, Lenovo ThinkCentre) — $150–300
- 16GB RAM minimum, don't compromise
- SSD for OS + Docker (476GB or more)
- 2× matching HDDs for ZFS mirror — same model matters
- UPS — ~$80 (learn from me, buy this first)

Total: ~$350–500

---

**Tweet 13:**
Next week: Ubuntu Server.

No GUI. Just a terminal. Setting up SSH so you never need a monitor attached again — and why my GPU almost stopped me before I started.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** The hardware decisions that make or break a home server

Most people building a home server spend hours choosing software and minutes choosing hardware.

That's backwards.

Software is config files — you can change it in an afternoon. Hardware is a physical object in your house. Getting it wrong means starting over, or living with the consequences for years.

Here's what I chose, why, and the surprise I didn't see coming.

---

**The machine**

I bought a used desktop PC. Intel i5-10600K, 16GB DDR4, and a GPU I added separately with ambitions I haven't fully delivered on yet. I spent about $350 on eBay.

I didn't need the latest hardware. I needed something that could run 20+ services 24 hours a day without drawing too much power and without breaking the bank.

A 3-year-old business desktop fits that perfectly — well-built, proven to be reliable, cheap on the used market, and designed to run continuously. New gaming hardware is optimized for peak performance; I needed something optimized for idle efficiency.

If you're doing this yourself: look for used business-class machines. Dell OptiPlex, HP EliteDesk, Lenovo ThinkCentre. They're abundant on eBay for $150–300 and have excellent Linux driver support.

---

**The storage decision — this is where it actually matters**

I have three storage devices doing completely different jobs, and I was deliberate about the boundaries between them.

**A 476GB SSD** holds two things: the operating system and everything Docker writes. I partitioned it with intention — 49GB for the OS root (Ubuntu Server runs lean), and 403GB for `/var`, which is where Docker keeps all its volumes and databases. PostgreSQL, SQLite, MariaDB — these do thousands of tiny random reads and writes per second. A spinning disk would be the bottleneck. The SSD handles it without noticing.

**Two 4TB hard drives** hold everything else: photos, music, movies, Nextcloud files. These are accessed sequentially — you open a photo, you stream a video. Spinning drives handle sequential reads fine, and they're far cheaper per gigabyte than SSDs.

I bought the same model for both drives: two WDC WD40EFZZ. That's not an accident — ZFS performs best when the mirror legs are identical.

---

**Why ZFS, and why it matters for a home server**

The two hard drives are configured as a ZFS mirror pool. I named it "tank." 3.5TB usable. Currently about 67GB in use.

This is more than just "two copies of your data." The difference is what happens with silent corruption.

Hard drives can return bad data without reporting an error. The drive thinks it's fine. Your RAID controller thinks it's fine. The bits on disk are wrong. You don't find out until you try to open a file and it's garbage — or until you restore a backup and discover the backup was already corrupted.

I know someone who learned this the hard way. Years of photos on a "mirrored" drive. Both legs had been silently corrupting data for months. Neither drive reported an error. By the time they noticed, both copies were bad.

ZFS checksums every single block of data. When it reads a file, it verifies the checksum. If the data doesn't match — even if the drive claims it's fine — ZFS pulls the correct copy from the mirror and heals the corrupted block. Automatically. In the background. You never know it happened.

That's the feature that lets me sleep well.

---

**RAM: the number that surprised me**

I have 16GB. The common advice is "1GB per TB of storage for the ZFS cache."

Right now, with 20+ services running, my live numbers are: 11GB used, 1.6GB free, 2GB of swap in use.

It works. But it's tighter than I expected. If I were speccing this today, I'd strongly consider 32GB — not because 16GB isn't enough, but because headroom is peace of mind.

16GB is the practical minimum. Don't go lower expecting it to be fine.

---

**The GPU — and the surprise I didn't see coming**

I added an AMD RDNA4 card with plans to use it for hardware-accelerated video transcoding in Jellyfin. Instead of the CPU decoding video in software, the GPU does it in milliseconds.

What I didn't know: RDNA4 is new enough that Ubuntu 24.04's default kernel doesn't support it. The standard kernel version (6.8) causes crashes. You need the Hardware Enablement (HWE) kernel — version 6.17 — and a GRUB boot parameter (`amdgpu.dc=0`) to prevent the GPU from destabilizing the system.

None of this is documented prominently anywhere. I found it after a few frustrating boot cycles.

The lesson isn't "avoid new hardware" — the lesson is "check kernel support before you buy." I'll cover the full kernel setup in the next episode.

---

**What I'd add that I haven't yet: a UPS**

An uninterruptible power supply is a battery that sits between the server and the wall. If the power cuts out, the server gets a few minutes of runtime to shut down cleanly.

ZFS is resilient against almost every failure mode. The one scenario I don't love: a sudden, unclean shutdown mid-write. It's unlikely to cause data loss — ZFS has a transaction model — but it's not the failure mode I want to test.

An $80 UPS removes that concern entirely. It's been on my list since before I started. It's still on the list.

I'm mentioning it here because I want you to buy it before I did.

---

**The full first-year cost:**

| Item | Cost |
|------|------|
| Used desktop PC | ~$350 |
| 2× 4TB WDC HDDs (eBay) | ~$60 |
| 476GB SSD (had one) | $0 |
| AMD RDNA4 GPU (had one) | $0 |
| Electricity (~40W idle) | ~$42/year |
| UPS (still pending) | ~$80 |
| **Total first year** | **~$532** |

Compare to what this replaces: Google Photos + Drive + Spotify + Plex Pass + 1Password = ~$588/year, every year, forever.

The hardware pays for itself in year one. Everything after that is yours.

---

Next week: Ubuntu Server. No graphical interface — just a terminal and SSH. And I'll explain the kernel issue with the GPU, what I had to install to fix it, and how to set up the server so you never need a monitor attached again.

What part of the hardware decision would you want more depth on?

---

## Visuals Needed

1. **Storage architecture diagram** — three devices, arrows showing what lives where (SSD: 49GB OS + 403GB /var Docker/DBs; HDD mirror: photos/music/media/Nextcloud — pool named "tank")
2. **ZFS checksum vs. RAID comparison** — two-column: what each catches, what each misses; the "silent corruption" scenario
3. **RAM reality check** — bar showing 16GB: ZFS ARC slice, OS, services, 1.6GB free, 2GB swap — not as much headroom as it sounds
4. **Recommended hardware shopping list** — formatted graphic with prices, "same model for both HDDs" callout, UPS highlighted as "buy this first"
