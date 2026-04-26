import json
import urllib.request
import urllib.error
import http.cookiejar
import time
import random

BASE = 'http://127.0.0.1:5000'

def main():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    phone = str(int(time.time()))[-8:]
    phone = phone + str(random.randint(10,99))
    print('Using phone:', phone)

    # Register admin
    reg = {'name':'AutoAdmin','address':'AutoLocation','phone':phone,'password':'apass123','is_admin':True,'admin_key':'adminkey'}
    req = urllib.request.Request(BASE + '/api/register', data=json.dumps(reg).encode('utf-8'), headers={'Content-Type':'application/json'})
    try:
        with opener.open(req) as r:
            print('REGISTER:', r.getcode(), r.read().decode())
    except urllib.error.HTTPError as e:
        print('REGISTER ERROR:', e.code, e.read().decode())
        return

    # Login as admin
    login = {'username':phone,'password':'apass123'}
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
