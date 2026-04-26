import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

BASE = 'http://127.0.0.1:5000'

def get(path):
    try:
        with urlopen(BASE + path) as r:
            return json.load(r)
    except Exception as e:
        print('GET', path, 'failed:', e)
        return None

def post(path, payload):
    data = json.dumps(payload).encode('utf-8')
    req = Request(BASE + path, data=data, headers={'Content-Type':'application/json'})
    try:
        with urlopen(req) as r:
            return r.status, r.read().decode('utf-8')
    except HTTPError as e:
        return e.code, e.read().decode('utf-8')
    except URLError as e:
        print('POST', path, 'failed:', e)
        return None, None

def main():
    print('Checking /api/vehicles')
    v = get('/api/vehicles')
    print('Vehicles:', v)

    print('\nPosting a test citizen to /api/citizens')
    status, body = post('/api/citizens', {'name':'Smoke Test','address':'Test','phone':'000'})
    print('POST status:', status, 'body:', body)

    print('\nFetching /api/citizens')
    c = get('/api/citizens')
    print('Citizens count:', len(c) if isinstance(c, list) else 'N/A')
    if isinstance(c, list):
        print('Last entry:', c[-1])

if __name__ == '__main__':
    main()
