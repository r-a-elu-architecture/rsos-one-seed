import os, json, urllib.request, sys, time
r = urllib.request.Request('https://openrouter.ai/api/v1/key', headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY']})
u = json.load(urllib.request.urlopen(r, timeout=20))['data']['usage']
print(json.dumps({'usage': u, 'utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()), 'tag': sys.argv[1] if len(sys.argv) > 1 else ''}))
