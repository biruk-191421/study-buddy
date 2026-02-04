import json
from urllib.request import Request, urlopen


def post_json(url, data):
    body = json.dumps(data).encode('utf-8')
    req = Request(url, data=body, headers={'Content-Type': 'application/json'})
    with urlopen(req) as resp:
        return resp.read().decode('utf-8'), resp.getcode()


def get(url):
    with urlopen(url) as resp:
        return resp.read().decode('utf-8'), resp.getcode()


if __name__ == '__main__':
    url = 'http://127.0.0.1:5000/api/signup'
    data = {'username': 'reflex_demo2', 'email': 'reflex2@example.com', 'password': 'pass123'}
    print('POST', url, data)
    print(post_json(url, data))

    stats_url = 'http://127.0.0.1:5000/api/stats/2'
    print('GET', stats_url)
    print(get(stats_url))
