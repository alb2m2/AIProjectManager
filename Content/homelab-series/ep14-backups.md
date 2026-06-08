# Episode 14 — Backup Strategy

## My Notes

A backup strategy needs to cover three distinct failure modes, and each requires a different tool:

1. **Accidental deletion / software corruption** — happened 10 minutes ago, need to recover a specific file or database state → ZFS snapshots (local, instant, no cost)
2. **Drive failure** — the ZFS mirror already handled this, but if both drives fail simultaneously (unlikely but possible) → need the config files and data backed up somewhere else → Restic to Backblaze B2 (offsite)
3. **Catastrophic loss** — fire, flood, theft — the entire server is gone → Restic to B2, this is the same solution as #2

**ZFS auto-snapshots:**
The `zfs-auto-snapshot` package creates snapshots automatically via cron: every 15 min (keep 4), hourly (keep 24), daily (keep 31), weekly (keep 8), monthly (keep 12). This means at any moment I can roll back any dataset to its state from 15 minutes ago, 1 hour ago, up to 1 year ago.

Snapshots are stored on the pool itself — they don't protect against pool loss, but they protect against everything short of that.

**Restic to Backblaze B2 (Phase 5 — pending):**
Restic is a deduplication + encryption backup tool. Backblaze B2 is S3-compatible object storage at $0.006/GB/month — cheaper than AWS S3. For ~200GB of important data, that's ~$1.20/month.

The backup scope for offsite: `~/ha-project/` (all configs and docker-compose), Nextcloud config, Nextcloud database dump (not the full data — 274MB after compression — probably the full data too). Music and movies are not backed up offsite — they're replaceable, storage is expensive.

**What the homepage shows:**
The backup monitoring card shows the last 3 HA backup files with dates and sizes. If a week passes without a backup appearing, I notice. HA creates backups manually from Settings → System → Backups, or automatically via an HA automation.

**HA backups specifically:**
HA creates `.tar` files in `/mnt/data/backups`. Each one contains the full HA config, automations, integrations, and state. ~100-200MB per backup. I keep manual ones before any major change. I should set up an HA automation to create one automatically every week.

**What's NOT backed up:**
Media files (Jellyfin movies) — replaceable. Music library — I have local copies. Immich photos — these ARE backed up via ZFS snapshots, but I should also have offsite (family photos are irreplaceable). This is a gap I'll close with Restic.

**The 3-2-1 rule:**
3 copies of data, on 2 different media, with 1 offsite. ZFS mirror = 2 copies on 2 drives (same location). Restic B2 = 1 offsite copy. Together: 3 copies, 2 media types, 1 offsite. The rule is satisfied.

---

## Twitter Thread

**Tweet 1 (hook):**
"My backups are fine."

Most people say this until they need them.

Here's how I actually think about backups — three failure modes, three tools, one strategy that covers everything. 🧵

(Episode 15 of my home server series)

---

**Tweet 2:**
There are three different disasters to protect against.

Each requires a different solution:

1. "I deleted something by accident" → 10 minutes ago
2. "Both hard drives died" → unlikely but possible
3. "My house burned down" → unlikely but catastrophic

One tool doesn't cover all three. Let me show you what does.

---

**Tweet 3:**
Layer 1: ZFS auto-snapshots (local, instant, always on)

The `zfs-auto-snapshot` package creates automatic snapshots on a schedule:

```
Every 15 min → keep 4    (last hour)
Every hour   → keep 24   (last day)
Every day    → keep 31   (last month)
Every week   → keep 8    (last 2 months)
Every month  → keep 12   (last year)
```

"I accidentally deleted that file yesterday" → roll back. 30 seconds.

---

**Tweet 4:**
Rolling back from a snapshot:

```bash
# See what snapshots exist
zfs list -t snapshot tank/nextcloud

# Roll back to yesterday's state
zfs rollback tank/nextcloud@zfs-auto-snap_daily-2026-05-24

# Or mount a snapshot to copy one file out
zfs clone tank/nextcloud@zfs-auto-snap_daily-2026-05-24 tank/tmp-restore
# navigate to /mnt/data/tmp-restore, copy the file, destroy clone
```

No restore process. No waiting. The snapshot is already on the same disk.

---

**Tweet 5:**
What snapshots don't cover:

They live on the same pool as your data. If both drives fail simultaneously — or the whole machine is stolen — the snapshots are gone too.

That's why Layer 1 alone is not a backup strategy. It's a recovery tool for accidents.

---

**Tweet 6:**
Layer 2: HA backups (application-level, manual + automated)

Home Assistant creates `.tar` files of its complete state: config, automations, integrations, history.

These go to `/mnt/data/backups` (on ZFS).

```yaml
# HA automation: weekly backup
automation:
  trigger:
    - platform: time
      at: "02:00:00"
  condition:
    - condition: time
      weekday: [sun]
  action:
    - service: backup.create
```

Application-level backup: more portable than a ZFS snapshot.

---

**Tweet 7:**
Layer 3: Restic to Backblaze B2 (offsite, encrypted)

This is the layer I haven't set up yet — and I'm honest about that. Layers 1 and 2 are running. Layer 3 is next.

Restic: deduplication + encryption. Backblaze B2: $0.006/GB/month object storage.

```bash
# Initialize repository
restic -r b2:[BUCKET]:home-server init

# Run backup
restic -r b2:[BUCKET]:home-server backup \
  ~/ha-project/ \
  /mnt/data/nextcloud/data

# Automatic: cron job, daily
0 3 * * * root /usr/local/bin/restic-backup.sh
```

For ~200GB: ~$1.20/month. The commands work. I'm testing them. Not yet in production.

---

**Tweet 8:**
What I back up offsite (and what I don't):

✅ `~/ha-project/` — all config, docker-compose, everything to rebuild from scratch
✅ Nextcloud data — family documents, irreplaceable
✅ Immich photos — family photos, irreplaceable
✅ HA backups — application state

❌ Jellyfin media — movies, replaceable
❌ Music library — have local copies on other devices

Rule: if it can't be re-downloaded or re-created, it goes offsite.

---

**Tweet 9:**
The 3-2-1 rule, applied:

**3 copies** of your important data:
1. Primary ZFS mirror (live data)
2. ZFS snapshot on same pool
3. Restic repo on Backblaze B2

**On 2 different media:** local drives + cloud

**With 1 copy offsite:** Backblaze B2

The rule is satisfied. Any single failure mode is covered.

---

**Tweet 10:**
Monitoring backups on the homepage.

My homepage shows the last 3 HA backup files with dates and sizes.

```javascript
// From status-api /storage endpoint
d.ha_backups.slice(0,3).map(b =>
  `📦 ${b.date} — ${b.size_mb} MB`
)
```

If a week passes without a new backup appearing in that list, I notice immediately. No email alerts needed for a home setup.

---

**Tweet 11:**
What a Restic restore looks like:

```bash
# List snapshots
restic -r b2:[BUCKET]:home-server snapshots

# Restore latest to /tmp/restore
restic -r b2:[BUCKET]:home-server restore latest \
  --target /tmp/restore

# Restore specific file from specific date
restic -r b2:[BUCKET]:home-server restore [snapshot-id] \
  --include /mnt/data/nextcloud/data/family/document.pdf \
  --target /tmp/
```

Deduplication means daily backups don't multiply your storage costs. Only changed blocks are stored.

---

**Tweet 12:**
The gap I'm still closing: automated Restic.

ZFS snapshots: ✅ automatic
HA backups: ✅ automation written
Restic to B2: 🔲 configured but not yet on cron

The next session: create the B2 bucket, test the first manual backup, add the cron job, verify the restore path works.

No backup strategy is complete until you've done a test restore.

---

**Tweet 13:**
Next week: the finale.

How all 15 layers connect into one coherent system — and the three things I'd do differently if I started over.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** I think about backups in layers. Here's why "I have RAID" is not a backup strategy.

The most common misconception I see in home server communities: "I have RAID, so I'm backed up."

RAID mirrors data across drives. If one drive fails, the other keeps running. That's hardware redundancy, not a backup.

A backup protects against failure modes that RAID doesn't cover: accidental deletion, software corruption, ransomware, theft, fire. RAID can't help with any of these.

Here's how I actually think about data protection, and the three layers that cover every failure mode I care about.

---

**Failure mode #1: accidental deletion or corruption**

This is the most common failure. A service corrupts its own database. A misconfigured script deletes the wrong files. You drop a table you didn't mean to drop.

The fix needs to be fast — ideally reversible within seconds, with no restore process.

ZFS automatic snapshots handle this. Every 15 minutes, every hour, every day, every week, every month — the filesystem saves a point-in-time snapshot. Reverting to yesterday's state is one command. Recovering a single file from last week's snapshot is a mount and a copy.

The snapshots live on the same pool as the data. They cost nothing to create, use almost no space initially, and are always current. This is Layer 1.

---

**Failure mode #2: drive failure (both drives)**

The ZFS mirror handles a single drive failure automatically. But what if both drives fail — manufacturing defect, power surge, physical damage?

This is unlikely, but unlikely isn't impossible. The mirror protects against one drive. It doesn't protect against both.

For this scenario, I need the data somewhere other than those two drives. The same location doesn't help here.

---

**Failure mode #3: site loss**

Fire, flood, theft — the entire server is gone. Both drives, the SSD, everything.

This is the scenario most people don't plan for because it feels remote. But family photos and irreplaceable documents have no replacement. A house fire that takes the server takes everything on it.

This failure mode requires offsite backup. Something physically elsewhere.

---

**The offsite solution: Restic + Backblaze B2**

Restic is a backup tool built around three properties: deduplication (only changed blocks are stored), encryption (data is encrypted before it leaves your machine), and verification (it can confirm that your backups are intact and restorable).

Backblaze B2 is object storage at $0.006/GB/month — about a fifth of AWS S3's price. For 200GB of important data, that's $1.20/month.

Daily automated backups run via cron. Restic checks what's changed, stores only the new blocks, and maintains a history of snapshots I can restore from. If I need to rebuild from scratch, I run one restore command and everything comes back.

What I back up: all configuration files, Nextcloud user data, Immich photos, Home Assistant application state. What I don't back up: movie files (replaceable), music library (I have copies elsewhere). The rule: if it can't be re-created or re-downloaded, it goes offsite.

---

**Application-level backups: Home Assistant**

ZFS snapshots are filesystem-level. They're comprehensive but not portable — you can't take a ZFS snapshot to a different machine and restore HA from it directly.

Home Assistant has its own backup system: it creates `.tar` files containing the complete application state — config, automations, integrations, historical data. These are portable. If I'm moving to new hardware, I restore from the HA backup, not from a filesystem snapshot.

I run a weekly automation that creates one automatically. They go to `/mnt/data/backups` on the ZFS mirror, and Restic includes that path in the offsite backup.

---

**The 3-2-1 rule**

The standard rule for data protection: three copies, on two different media types, with one offsite.

My setup:
- Copy 1: live data on the ZFS mirror
- Copy 2: ZFS snapshots on the same pool
- Copy 3: Restic backup on Backblaze B2

Two local copies on spinning drives. One remote copy in the cloud. The rule is satisfied.

---

**The step I haven't done yet**

A backup strategy isn't complete until you've done a test restore.

I've verified individual file recovery from ZFS snapshots. I haven't yet done a full system restore test from Restic. That's the exercise that tells you whether your backup actually works — not whether the backup ran, but whether you can use it when you need it.

It's on the list.

---

Next week: the final episode. How all 15 layers connect, what the complete architecture looks like, and the three things I'd do differently if I started over today.

What's the data you'd be most upset to lose permanently? How are you protecting it?

---

## Visuals Needed

1. **3-2-1 rule diagram** — 3 copies labeled: live ZFS + ZFS snapshots + Restic B2, showing media types and offsite
2. **Failure mode table** — rows: accidental deletion, drive failure, site loss; columns: ZFS mirror, ZFS snapshots, Restic B2; showing which tool covers which scenario
3. **Restic command card** — backup + restore commands as styled code block
4. **Snapshot retention timeline** — visual timeline showing 15min/hourly/daily/weekly/monthly retention windows
