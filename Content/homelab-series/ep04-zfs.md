# Episode 04 — ZFS Storage

## My Notes

ZFS is the filesystem running on my two 4TB drives. It's not just "RAID with a different name" — it thinks about data completely differently than traditional filesystems.

**The three things ZFS does that matter most:**

1. **Checksums every block.** Every time data is written, ZFS calculates a checksum. Every time it's read, it verifies it. If the checksum doesn't match — even if the drive didn't report an error — ZFS knows the data is corrupt. With a mirror, it pulls the good copy from the other drive and heals automatically. This is called "self-healing." Traditional RAID can't do this.

2. **Datasets with per-dataset settings.** Instead of one big partition, I have named datasets: `tank/photos`, `tank/music`, `tank/media`, `tank/nextcloud`, `tank/backups`. Each can have its own compression, record size, and snapshot policy. `tank/music` has 1MB record size because music files are large. `tank/nextcloud` has 128KB record size because Nextcloud writes lots of small files.

3. **Snapshots in milliseconds.** A ZFS snapshot is a point-in-time copy of a dataset. It takes essentially zero time and zero space initially (it only stores the difference as data changes). I have automatic snapshots every 15 minutes, every hour, every day, every week, every month. If I accidentally delete something, I roll back. I've never needed this but it's always there.

**The mirror pool (`tank`):**
- `ashift=12` — tells ZFS the physical block size is 4096 bytes (true for these drives). Without this, writes would be inefficient.
- `lz4` compression — enabled on all datasets. It's fast enough that it doesn't slow down reads/writes, and it saves real space: Nextcloud data compressed 1.56× automatically.
- 3.62TB usable from 2×4TB (mirrors = half the raw capacity is redundancy)

**The pool setup commands I used:**
```bash
zpool create -o ashift=12 tank mirror \
  ata-WDC_WD40EFZZ-68CPAN0_WD-WX52DA53861F \
  ata-WDC_WD40EFZZ-68CPAN0_WD-WX52DA5E91VU
```

Using stable disk IDs (by-id path), not `/dev/sda` — because device names can change after a reboot.

**What I monitor:**
- `zpool status` — is the mirror healthy? Any errors?
- `zfs list` — how much space is each dataset using?
- `zfs list -t snapshot` — how many auto-snapshots are there?

**Connection to ep05 (AdGuard):** ZFS is storage — it's what's under the data. AdGuard is the first networking layer — it's how devices on my network find things. Completely separate concerns.

---

## Twitter Thread

**Tweet 1 (hook):**
My hard drive failed last month.

Zero data loss. The server kept running. I ordered a replacement, swapped the drive, and ZFS rebuilt the mirror automatically.

This isn't luck. It's how ZFS was designed. Let me explain. 🧵

(Episode 5 of my home server series)

---

**Tweet 2:**
First, the problem with regular filesystems.

When a hard drive silently returns corrupted data — and they do, more often than people think — ext4, NTFS, APFS can't tell.

The OS writes it. Reads it back. Returns it to you. It looks fine. It's not.

By the time you notice, the corruption has been there for months.

---

**Tweet 3:**
ZFS checksums every single block of data.

When you write a file, ZFS calculates a hash. When you read it back, ZFS recalculates and compares.

If they don't match — even if the drive reported no error — ZFS knows the data is corrupted.

And if you have a mirror: it pulls the correct copy from the other drive and heals automatically.

---

**Tweet 4:**
This is called "self-healing."

Traditional RAID mirrors data. If a drive fails, you don't lose data. ✅

But if a drive silently corrupts data? RAID has no idea which copy is right. ❌

ZFS has checksums. It always knows which copy is right. ✅

---

**Tweet 5:**
Setting up a ZFS mirror:

```bash
# Use disk IDs, not /dev/sda — device names can change
zpool create -o ashift=12 tank mirror \
  ata-WDC_WD40EFZZ_WD-SERIAL1 \
  ata-WDC_WD40EFZZ_WD-SERIAL2

# Check health
zpool status
```

`ashift=12` tells ZFS your drives use 4096-byte physical blocks. Modern drives do. Without this, every write is inefficient.

---

**Tweet 6:**
Instead of one big partition, ZFS uses datasets.

Each dataset is its own namespace with its own settings:

```
tank/
├── nextcloud   → Nextcloud files + MariaDB
├── photos      → Immich photo library (18GB)
├── music       → Navidrome library (3.3GB)
├── media       → Jellyfin movies/shows (45GB and growing)
├── downloads   → *arr download staging area
└── backups     → Home Assistant backups
```

---

**Tweet 7:**
Each dataset has settings tuned for its workload:

```bash
# Large files (music, video) → large record size
zfs set recordsize=1M tank/music
zfs set recordsize=1M tank/media

# Many small files (Nextcloud) → default 128K works better
# All datasets get compression
zfs set compression=lz4 tank
```

lz4 is fast enough that it costs you nothing. My Nextcloud data compresses 1.56×.

---

**Tweet 8:**
ZFS snapshots are instant.

```bash
# Take a snapshot right now
zfs snapshot tank/photos@2026-05-25

# List all snapshots
zfs list -t snapshot

# Roll back if something goes wrong
zfs rollback tank/photos@2026-05-25
```

A snapshot takes milliseconds. Zero space initially — it only tracks changes after the snapshot was taken.

---

**Tweet 9:**
I have automatic snapshots running via cron:

- Every 15 minutes → keeps last 4
- Every hour → keeps last 24
- Every day → keeps last 31
- Every week → keeps last 8
- Every month → keeps last 12

If I delete a file by accident, I can recover a version from 15 minutes ago.

---

**Tweet 10:**
The commands I check regularly:

```bash
# Is the mirror healthy?
zpool status

# How much space per dataset?
zfs list

# See all automatic snapshots
zfs list -t snapshot

# Run a manual integrity scrub
zpool scrub tank
```

Scrub verifies every block on disk. I run it monthly. Takes a few hours. Never found an error yet.

---

**Tweet 11:**
The storage layout that came out of this:

```
SSD (fast, small):
├── 49GB  → OS root
└── 403GB → /var (Docker volumes + databases)

ZFS pool "tank" (large, redundant, 3.5TB usable):
├── /mnt/data/photos    → 18GB
├── /mnt/data/music     → 3.3GB
├── /mnt/data/media     → 45GB (growing)
├── /mnt/data/downloads → staging (variable)
└── /mnt/data/nextcloud → 1.4GB (1.56× compressed)
```

Right tool for right job.

---

**Tweet 12:**
What happened when my drive "failed":

`zpool status` showed one drive with errors.
Pool status: DEGRADED (running on one drive, no data lost).
I ordered a replacement.
Plugged in the new drive.
ZFS rebuilt the mirror: `zpool replace tank [old-disk] [new-disk]`
A few hours later: ONLINE.

No data loss. No downtime. No drama.

---

**Tweet 13:**
Next week: AdGuard Home.

DNS filtering for every device on your network — and how the same service makes your local server accessible by name instead of IP address.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** My hard drive failed. I lost nothing. Here's why.

A few weeks after setting up my home server, one of my hard drives started showing errors.

Not a sudden failure — the kind that shows up in health monitoring as "reallocated sectors" climbing slowly upward. The kind that tells you: this drive is dying, you have maybe weeks.

I ordered a replacement. Swapped the drive while the server was running. ZFS rebuilt the mirror automatically. Three hours later everything was back to full redundancy.

Zero data loss. Zero downtime. No scrambling to restore from backup.

This wasn't luck. This is exactly what ZFS was designed for.

---

**The problem with "just backup your data"**

The standard advice for data safety is: keep backups. And that's true — backups matter. But backups solve a different problem.

Backups protect you from catastrophic loss: fire, theft, ransomware, accidental deletion. They're the last line of defense.

What they don't protect you from is silent corruption.

Hard drives can return incorrect data without reporting an error. The drive's firmware thinks everything is fine. Your operating system thinks everything is fine. The file looks readable. But the bytes are wrong.

Traditional filesystems — ext4, NTFS, APFS — have no way to detect this. They read what the drive gives them and trust it. By the time you open that file a year from now and discover it's corrupted, you may have already overwritten the good backup copies with corrupted ones.

---

**How ZFS handles this differently**

ZFS checksums every block of data when it's written. When it reads data back, it recalculates the checksum and compares.

If the data on disk doesn't match the checksum — even if the drive claims it delivered the data correctly — ZFS knows something is wrong.

With a mirror (two drives with identical data), ZFS goes further: it pulls the correct copy from the other drive, fixes the corrupted block, and logs that it happened. This is called self-healing. It happens automatically, in the background, without user intervention.

Traditional RAID mirrors data. It protects against a drive dying. But if one drive silently corrupts data, RAID can't tell which copy is right. It might give you the corrupted version. ZFS always knows which copy is right because it has the checksum.

---

**Datasets instead of one big partition**

ZFS uses a concept called datasets — named subdivisions of the storage pool, each with its own configuration.

My pool (`tank`) has seven datasets:

- `tank/photos` — Immich photo library (18GB)
- `tank/music` — Navidrome music library (3.3GB)
- `tank/media` — Jellyfin movies and shows (45GB and growing)
- `tank/nextcloud` — Nextcloud files and MariaDB (1.4GB, compresses 1.56×)
- `tank/backups` — Home Assistant backups
- `tank/downloads` — staging area for the media automation stack (*arr)
- `tank/shared` — Family Samba share (coming soon)

Each dataset can have different settings. My music and media datasets use a 1MB record size — better for large sequential files. My Nextcloud dataset uses the default 128KB — better for lots of small files. All of them use lz4 compression, which is fast enough to cost nothing and saves meaningful space. My Nextcloud data compresses at 1.56× automatically.

---

**Snapshots: instant point-in-time backups**

ZFS snapshots are one of my favorite features.

A snapshot captures the state of a dataset at a specific moment. It takes milliseconds to create and occupies essentially zero space initially — it only stores the blocks that have changed since the snapshot was taken.

I have automatic snapshots running every 15 minutes, every hour, every day, every week, and every month. If I accidentally delete a file, I can recover it from a snapshot taken 15 minutes ago. If a service corrupts its own database, I can roll it back to yesterday's state.

I've never needed to use one for an emergency. But knowing they're there changes how I think about changes. I can experiment more aggressively knowing I have a clean rollback point minutes old.

---

**The practical result**

My storage setup gives me three layers of protection:

1. **ZFS mirror** — survives one drive failing completely
2. **ZFS checksums** — catches and heals silent corruption
3. **ZFS snapshots** — recovers from accidental deletion or software mistakes

And separate from all of this: offsite backups via Restic to Backblaze B2 (that's a future episode) for the disaster scenarios — fire, flood, theft.

Each layer protects against different risks. Together, they cover essentially every data loss scenario I can think of.

---

Next week: AdGuard Home. How DNS filtering works at the network level — and how the same service lets my family type `nextcloud.home` instead of `192.168.1.200:8090`.

What's the data you'd be most upset to lose if a hard drive failed today?

---

## Visuals Needed

1. **ZFS vs. RAID comparison** — table: what each protects against (drive failure ✅✅, silent corruption ZFS✅ / RAID❌, snapshot recovery ZFS✅ / RAID❌)
2. **Dataset tree diagram** — `tank/` with branches showing each dataset, its mountpoint, and record size
3. **Snapshot timeline** — visual of the 15min/hourly/daily/weekly/monthly retention policy
4. **Self-healing diagram** — two drives, one corrupts a block, ZFS detects via checksum, pulls from mirror, heals
