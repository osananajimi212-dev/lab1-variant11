import requests


for address in ('/', '/net'):
    response = requests.get('http://127.0.0.1:5000' + address, timeout=10)
    print(address, response.status_code)
    if response.status_code != 200:
        raise SystemExit(1)
