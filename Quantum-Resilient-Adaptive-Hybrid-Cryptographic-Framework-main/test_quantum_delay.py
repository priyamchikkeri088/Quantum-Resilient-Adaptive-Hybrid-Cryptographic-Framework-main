if __name__ == "__main__":
    import json
    import urllib.request
    import time

    # Send a high-risk message
    data = json.dumps({'message': 'Test quantum field', 'risk': 'high'}).encode()
    req = urllib.request.Request('http://127.0.0.1:5000/send', data=data, headers={'Content-Type': 'application/json'})
    r = urllib.request.urlopen(req)
    print('Send status:', r.status)

    # Wait for background thread to complete
    time.sleep(3)

    # Fetch messages to see if quantum field is populated
    r = urllib.request.urlopen('http://127.0.0.1:5000/messages')
    data = json.loads(r.read().decode())
    if data['messages']:
        msg = data['messages'][-1]
        print('Last message quantum field:', msg.get('quantum', 'NOT FOUND'))
