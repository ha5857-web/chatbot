import json, os, re, sys
WANT = os.environ.get("IOS_MAJOR", "")
data = json.load(sys.stdin)["devices"]
best = None
for rt, devs in data.items():
    m = re.search(r"iOS-(\d+)-(\d+)", rt)
    if not m:
        continue
    ver = (int(m.group(1)), int(m.group(2)))
    if WANT and str(ver[0]) != WANT:
        continue
    for d in devs:
        if not d.get("isAvailable", True):
            continue
        n = d["name"]
        if not re.fullmatch(r"iPhone \d+( Pro)?", n):
            continue
        key = (ver, "Pro" not in n)
        if best is None or key > best[0]:
            best = (key, d["udid"], n, "%d.%d" % ver)
print("%s|%s|%s" % (best[1], best[2], best[3]))
