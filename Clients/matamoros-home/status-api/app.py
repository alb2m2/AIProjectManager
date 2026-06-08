from flask import Flask, jsonify
import docker
import psutil
import platform
import time
import os
import re
import json
import urllib.request
import feedparser

app = Flask(__name__)

DISK_ROOT = '/rootfs' if os.path.exists('/rootfs') else '/'
HA_URL    = os.environ.get('HA_URL', 'http://localhost:8123')
HA_TOKEN  = os.environ.get('HA_TOKEN', '')
HOME_LAT  = float(os.environ.get('HOME_LAT', '33.9308'))
HOME_LON  = float(os.environ.get('HOME_LON', '-84.3733'))
HOME_CITY = os.environ.get('HOME_CITY', '')
HOME_STATE= os.environ.get('HOME_STATE', '')

_NEWS = {
    'general': [
        {'url': 'https://feeds.reuters.com/reuters/topNews',              'source': 'Reuters',  'bias': 'center'},
        {'url': 'http://feeds.bbci.co.uk/news/world/rss.xml',            'source': 'BBC',      'bias': 'center'},
        {'url': 'https://feeds.npr.org/1001/rss.xml',                    'source': 'NPR',      'bias': 'center-left'},
        {'url': 'https://www.theguardian.com/world/rss',                 'source': 'Guardian', 'bias': 'left'},
    ],
    'local': [
        {'url': 'https://www.ajc.com/arc/outboundfeeds/rss/',            'source': 'AJC',      'bias': 'local'},
        {'url': 'https://www.wsbtv.com/news/local/rss.xml',              'source': 'WSB-TV',   'bias': 'local'},
    ],
    'honduras': [
        {'url': 'https://news.google.com/rss/search?q=Honduras&hl=es&gl=HN&ceid=HN:es', 'source': 'Honduras', 'bias': 'hn'},
        {'url': 'https://news.google.com/rss/search?q=noticias+Honduras&hl=es',          'source': 'HN News',  'bias': 'hn'},
    ],
    'tech': [
        {'url': 'https://feeds.arstechnica.com/arstechnica/index',       'source': 'Ars',      'bias': 'tech'},
        {'url': 'https://techcrunch.com/feed/',                          'source': 'TechCrunch','bias': 'tech'},
    ],
    'barcelona': [
        {'url': 'http://feeds.bbci.co.uk/sport/football/teams/barcelona/rss.xml', 'source': 'Barça BBC','bias': 'soccer'},
        {'url': 'https://news.google.com/rss/search?q=FC+Barcelona&hl=en&gl=US&ceid=US:en', 'source': 'Barça News','bias': 'soccer'},
    ],
    'realmadrid': [
        {'url': 'http://feeds.bbci.co.uk/sport/football/teams/real-madrid/rss.xml', 'source': 'Madrid BBC','bias': 'soccer'},
        {'url': 'https://news.google.com/rss/search?q=Real+Madrid&hl=en&gl=US&ceid=US:en', 'source': 'Madrid News','bias': 'soccer'},
    ],
    'food': [
        {'url': 'https://news.google.com/rss/search?q=recetas+comida&hl=es', 'source': 'Recetas', 'bias': 'food'},
        {'url': 'https://www.bonappetit.com/feed/rss',                        'source': "Bon App't", 'bias': 'food'},
    ],
}

USER_FEEDS = {
    'alberto':   ['general', 'honduras', 'tech', 'barcelona', 'realmadrid'],
    'mary':      ['food', 'honduras', 'general', 'local'],
    'angel':     ['barcelona', 'general', 'local'],
    'alejandro': ['realmadrid', 'general', 'local'],
    'default':   ['general', 'local'],
}

def get_feeds(user):
    cats = USER_FEEDS.get(user.lower(), USER_FEEDS['default'])
    feeds = []
    for cat in cats:
        feeds.extend(_NEWS.get(cat, []))
    return feeds

FEEDS = get_feeds('default')

def get_os_name():
    try:
        prefix = '/rootfs' if os.path.exists('/rootfs') else ''
        with open(prefix + '/etc/os-release') as f:
            for line in f:
                if line.startswith('PRETTY_NAME='):
                    return line.split('=', 1)[1].strip().strip('"')
    except Exception:
        pass
    return platform.system() + ' ' + platform.release()

def get_cpu_model():
    try:
        prefix = '/rootfs' if os.path.exists('/rootfs') else ''
        with open(prefix + '/proc/cpuinfo') as f:
            for line in f:
                if 'model name' in line:
                    return re.sub(r'\s+', ' ', line.split(':', 1)[1]).strip()
    except Exception:
        pass
    return platform.processor() or 'Unknown CPU'

def get_hostname():
    try:
        with open('/host/hostname') as f:
            return f.read().strip()
    except Exception:
        return platform.node()

def ha_get(path):
    if not HA_TOKEN:
        return None
    try:
        req = urllib.request.Request(
            f'{HA_URL}/api/{path}',
            headers={'Authorization': f'Bearer {HA_TOKEN}', 'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())
    except Exception:
        return None

def reverse_geocode(lat, lon):
    """Return (city, state) from lat/lon using Nominatim. Falls back to ('', '')."""
    try:
        url = f'https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json&zoom=10'
        req = urllib.request.Request(url, headers={'User-Agent': 'ElectricalMasters-HCC/1.0'})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read())
        addr = data.get('address', {})
        city  = addr.get('city') or addr.get('town') or addr.get('village') or addr.get('county', '')
        state = addr.get('state', '')
        return city, state
    except Exception:
        return '', ''

@app.route('/location')
def location():
    lat, lon = HOME_LAT, HOME_LON
    # Try HA config for coordinates (requires HA_TOKEN)
    cfg = ha_get('config')
    if cfg:
        lat = cfg.get('latitude', lat)
        lon = cfg.get('longitude', lon)
    else:
        zone = ha_get('states/zone.home')
        if zone:
            attrs = zone.get('attributes', {})
            lat = attrs.get('latitude', lat)
            lon = attrs.get('longitude', lon)
    # Always reverse geocode coordinates → city name
    city, state = reverse_geocode(lat, lon)
    if not city:
        city, state = HOME_CITY, HOME_STATE
    resp = jsonify({'lat': lat, 'lon': lon, 'city': city, 'state': state})
    resp.headers['Access-Control-Allow-Origin'] = '*'
    return resp

@app.route('/news')
def news():
    from flask import request as freq
    user = freq.args.get('user', 'default')
    feeds = get_feeds(user)
    items = []
    for feed_info in feeds:
        try:
            feed = feedparser.parse(feed_info['url'])
            for entry in feed.entries[:3]:
                items.append({
                    'title':  entry.get('title', ''),
                    'link':   entry.get('link', '#'),
                    'source': feed_info['source'],
                    'bias':   feed_info['bias'],
                })
        except Exception:
            pass
    resp = jsonify({'items': items})
    resp.headers['Access-Control-Allow-Origin'] = '*'
    return resp

@app.route('/status')
def status():
    client = docker.from_env()

    containers = []
    for c in client.containers.list(all=True):
        containers.append({'name': c.name, 'status': c.status})

    mem  = psutil.virtual_memory()
    disk = psutil.disk_usage(DISK_ROOT)
    uptime_sec = int(time.time() - psutil.boot_time())
    days  = uptime_sec // 86400
    hours = (uptime_sec % 86400) // 3600
    mins  = (uptime_sec % 3600) // 60
    uptime_str = (f"{days}d " if days else "") + f"{hours}h {mins}m"

    prefix = '/rootfs' if os.path.exists('/rootfs') else ''
    partition_map = [
        ('System',   prefix + '/'),
        ('ZFS Pool', prefix + '/mnt/data'),
    ]
    disks = []
    for label, path in partition_map:
        try:
            u = psutil.disk_usage(path)
            disks.append({
                'label':   label,
                'total':   round(u.total / 1024**3, 1),
                'used':    round(u.used  / 1024**3, 1),
                'percent': u.percent,
            })
        except Exception:
            pass

    system = {
        'hostname':    get_hostname(),
        'user':        'amatamoros',
        'os':          get_os_name(),
        'kernel':      platform.release(),
        'cpu_model':   get_cpu_model(),
        'cpu_count':   psutil.cpu_count(),
        'cpu_percent': psutil.cpu_percent(interval=0.5),
        'ram_total':   round(mem.total  / 1024**3, 1),
        'ram_used':    round(mem.used   / 1024**3, 1),
        'ram_percent': mem.percent,
        'disk_total':  round(disk.total / 1024**3, 1),
        'disk_used':   round(disk.used  / 1024**3, 1),
        'disk_percent':disk.percent,
        'disks':       disks,
        'uptime':      uptime_str,
    }

    resp = jsonify({'containers': containers, 'system': system})
    resp.headers['Access-Control-Allow-Origin'] = '*'
    return resp

@app.route('/backups')
def backups():
    prefix = '/rootfs' if os.path.exists('/rootfs') else ''

    # ZFS dataset breakdown
    zfs_paths = [
        ('Photos',     prefix + '/mnt/data/photos'),
        ('Music',      prefix + '/mnt/data/music'),
        ('Media',      prefix + '/mnt/data/media'),
        ('Nextcloud',  prefix + '/mnt/data/nextcloud'),
        ('HA Backups', prefix + '/mnt/data/backups'),
    ]
    zfs_datasets = []
    for label, path in zfs_paths:
        try:
            u = psutil.disk_usage(path)
            zfs_datasets.append({
                'label':   label,
                'total':   round(u.total / 1024**3, 1),
                'used':    round(u.used  / 1024**3, 1),
                'percent': round(u.percent, 1),
            })
        except Exception:
            pass

    # Backrest post-backup hook writes /config/last-backup.json
    restic = {'status': None, 'last_run': None, 'snapshot_id': None, 'duration_ms': None}
    status_candidates = [
        prefix + '/home/amatamoros/ha-project/backrest/config/last-backup.json',
        '/home/amatamoros/ha-project/backrest/config/last-backup.json',
    ]
    for status_path in status_candidates:
        if not os.path.exists(status_path):
            continue
        try:
            with open(status_path) as f:
                data = json.loads(f.read())
            restic['status']      = 'ok' if data.get('status') in ('success', 'ok') else 'error' if data.get('status') == 'error' else data.get('status')
            restic['last_run']    = data.get('timestamp', '').replace('T', ' ').replace('Z', ' UTC')
            restic['snapshot_id'] = data.get('snapshot_id') or None
            ms = data.get('duration_ms')
            if ms:
                restic['duration'] = f"{int(ms)//1000}s"
        except Exception:
            pass
        break

    resp = jsonify({'zfs_datasets': zfs_datasets, 'restic': restic})
    resp.headers['Access-Control-Allow-Origin'] = '*'
    return resp


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081, debug=False)
