from flask import Flask, jsonify
import docker
import psutil
import platform
import time
import os
import feedparser

app = Flask(__name__)

DISK_ROOT = '/rootfs' if os.path.exists('/rootfs') else '/'

FEEDS = [
    {'url': 'https://feeds.reuters.com/reuters/topNews',                'source': 'Reuters',  'bias': 'center'},
    {'url': 'http://feeds.bbci.co.uk/news/world/rss.xml',              'source': 'BBC',       'bias': 'center'},
    {'url': 'https://feeds.npr.org/1001/rss.xml',                      'source': 'NPR',       'bias': 'center-left'},
    {'url': 'https://moxie.foxnews.com/google-publisher/world.xml',    'source': 'Fox News',  'bias': 'right'},
    {'url': 'https://www.theguardian.com/world/rss',                   'source': 'Guardian',  'bias': 'left'},
    {'url': 'https://www.ajc.com/arc/outboundfeeds/rss/',              'source': 'AJC',       'bias': 'local'},
    {'url': 'https://www.wsbtv.com/news/local/rss.xml',                'source': 'WSB-TV',    'bias': 'local'},
    {'url': 'https://www.manutd.com/en/news/rss',                                                        'source': 'Man Utd',   'bias': 'manutd'},
    {'url': 'http://feeds.bbci.co.uk/sport/football/teams/manchester-united/rss.xml',                   'source': 'BBC Sport', 'bias': 'manutd'},
    {'url': 'https://www.manchestereveningnews.co.uk/sport/football/manchester-united-fc/?service=rss', 'source': 'MEN',       'bias': 'manutd'},
]

@app.route('/news')
def news():
    items = []
    for feed_info in FEEDS:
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

    try:
        with open('/host/hostname') as f:
            hostname = f.read().strip()
    except Exception:
        hostname = platform.node()

    # All partitions
    prefix = '/rootfs' if os.path.exists('/rootfs') else ''
    partition_map = [
        ('System',    prefix + '/'),
        ('Docker',    prefix + '/var/lib/docker'),
        ('Home',      prefix + '/home'),
        ('Nextcloud', prefix + '/mnt/nextcloud'),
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
        'hostname':     hostname,
        'cpu_percent':  psutil.cpu_percent(interval=0.5),
        'cpu_count':    psutil.cpu_count(),
        'ram_total':    round(mem.total   / 1024**3, 1),
        'ram_used':     round(mem.used    / 1024**3, 1),
        'ram_percent':  mem.percent,
        'disk_total':   round(disk.total  / 1024**3, 1),
        'disk_used':    round(disk.used   / 1024**3, 1),
        'disk_percent': disk.percent,
        'disks':        disks,
        'uptime':       uptime_str,
    }

    resp = jsonify({'containers': containers, 'system': system})
    resp.headers['Access-Control-Allow-Origin'] = '*'
    return resp

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081, debug=False)
