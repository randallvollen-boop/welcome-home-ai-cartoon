"""Optional queue interface for a compatible server you control."""
import http.client
import json
import os
from pathlib import Path
import sys
import time
from urllib.parse import urlsplit, quote


def required(key):
    value = os.environ.get(key, '').strip()
    if not value:
        raise SystemExit(f'Set {key} before using remote rendering. See docs/HOW_TO.md.')
    return value


endpoint = urlsplit(required('BLENDER_URL'))
credential = required('BLENDER_TOKEN')
if endpoint.scheme not in ('https', 'http') or not endpoint.hostname or endpoint.username or endpoint.query or endpoint.fragment:
    raise SystemExit('BLENDER_URL must be an HTTP(S) base URL without credentials, query or fragment.')
project = required('BLENDER_PROJECT').rstrip('/')
if not project.startswith('/') or not project.endswith('/welcome-home'):
    raise SystemExit('BLENDER_PROJECT must be the absolute remote project directory ending in /welcome-home.')


def request(method, resource, data=None, media='application/json'):
    transport = http.client.HTTPSConnection if endpoint.scheme == 'https' else http.client.HTTPConnection
    headers = {'Content-Type': media, 'Authorization': f'Bearer {credential}',
               'X-Agent': 'public-client'}
    while True:
        conn = transport(endpoint.hostname, endpoint.port, timeout=15)
        try:
            conn.connect()
            break
        except (ConnectionRefusedError, TimeoutError):
            conn.close()
            print('Waiting for the queue to accept connections.', file=sys.stderr)
            time.sleep(20)
    try:
        conn.sock.settimeout(600)
        conn.request(method, endpoint.path.rstrip('/') + resource, data, headers)
        reply = conn.getresponse()
        if not 200 <= reply.status < 300:
            raise SystemExit(f'Queue returned HTTP {reply.status} on {method}. Inspect the queue before retrying.')
        return reply.read()
    finally:
        conn.close()


def req(method, path, raw=None):
    return json.loads(request(method, path, raw, 'application/octet-stream'))


def job(route, body):
    payload = json.dumps({**body, 'async': True}).encode()
    receipt = json.loads(request('POST', route, payload))
    number = int(receipt['job'])
    print(f'Queue receipt {number}', flush=True)
    while True:
        time.sleep(4)
        try:
            report = json.loads(request('GET', f'/jobs/{number}'))
        except (OSError, http.client.HTTPException):
            continue
        if report['status'] in {'done', 'error', 'cancelled'}:
            return report


def download(remote, local):
    data = request('GET', '/files/' + quote(remote))
    path = Path(local)
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(data)
