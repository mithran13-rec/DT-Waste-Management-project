import json
import urllib.request
import urllib.error
import http.cookiejar

BASE = 'http://127.0.0.1:5000'

def main():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    # Try to register admin
    reg = {'name':'AdminUser','address':'AdminHQ','phone':'99999','password':'adminpass','is_admin':True,'admin_key':'adminkey'}
    req = urllib.request.Request(BASE + '/api/register', data=json.dumps(reg).encode('utf-8'), headers={'Content-Type':'application/json'})
    try:
        with opener.open(req) as r:
            print('REGISTER:', r.getcode(), r.read().decode())
    except urllib.error.HTTPError as e:
        print('REGISTER ERROR:', e.code, e.read().decode())

    # Login as admin
    login = {'username':'99999','password':'adminpass'}
    req = urllib.request.Request(BASE + '/api/login', data=json.dumps(login).encode('utf-8'), headers={'Content-Type':'application/json'})
    try:
        with opener.open(req) as r:
            print('LOGIN:', r.getcode(), r.read().decode())
    except urllib.error.HTTPError as e:
        print('LOGIN ERROR:', e.code, e.read().decode())
        return

    # Fetch users (should be allowed for admin)
    try:
        with opener.open(BASE + '/api/users') as r:
            print('USERS:', r.getcode())
            print(r.read().decode())
    except urllib.error.HTTPError as e:
        print('USERS ERROR:', e.code, e.read().decode())

if __name__ == '__main__':
    main()
