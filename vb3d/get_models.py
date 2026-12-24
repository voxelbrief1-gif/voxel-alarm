import sys, json, gzip, urllib.request, os
H = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'render'}), timeout=180).read()
ids = [l.split()[0] for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; P = json.loads(gzip.decompress(get(H + 'object-paths.json.gz')))
for i in ids: open(f'{sys.argv[2]}/{i}.glb', 'wb').write(get(H + P[i])); print('model', i)
