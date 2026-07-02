import json
import urllib.request
import urllib.error

data = json.dumps({'message': 'Test high risk', 'risk': 'high'}).encode()
req = urllib.request.Request('http://127.0.0.1:5000/send', data=data, headers={'Content-Type': 'application/json'})

try:
    r = urllib.request.urlopen(req)
    print('Status:', r.status)
    print('Response:', r.read().decode()[:300])
except urllib.error.HTTPError as e:
    print('Error:', e.code)
    print(e.read().decode()[:500])
except Exception as e:
    print('Exception:', e)
