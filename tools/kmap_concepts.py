"""보호자 안내서 지도: 주제 안의 '개념' 노드와 개념끼리의 연결 (브레인스토밍 지도).

- 질문 하나가 개념 두세 개를 함께 다루면 그 개념들이 서로 이어진다.
  예) "항생제를 먹다가 중간에 끊으면 내성이 생기나요?" → [복용·중단] ─ [항생제 내성]
- 개념은 두 종류다.
  · 대상 개념(E): 열성경련, 스테로이드, 탈수처럼 이름이 있는 것. 같은 key 는 다른 주제와도 이어진다.
    다른 주제의 자기 key(self)와 같으면 그 주제로 이어진다 (예: 모세기관지염의 '천식' → 소아 천식).
  · 측면 개념(기본·원인·증상·진단·치료·응급·생활·경과): 그 주제 안에서만 쓰고 다른 주제와 잇지 않는다.

결과: topic["self"]=key, topic["cn"]=[{"k","t","x"(1=다른 주제와 이음)}], item["c"]=[개념 번호…]
실행: python3 tools/kmap_concepts.py  (-v: 주제끼리 잇는 개념 목록)
대상 개념 이름표는 concepts_labels.tsv (key<TAB>11개 언어, | 로 구분), 주제별 설정은 concepts_topics.tsv
"""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kmap_tree as KT

LANGS = KT.LANGS
KM = KT.KM

E = {}
for line in open(os.path.join(HERE, "concepts_labels.tsv"), encoding="utf-8"):
    line = line.rstrip("\n")
    if not line.strip() or line.startswith("#"): continue
    k, rest = line.split("=", 1)
    E[k.strip()] = KT.row(rest)

T = {}   # 주제 제목 → (자기 key, [(대상 key, 정규식)…])
for line in open(os.path.join(HERE, "concepts_topics.tsv"), encoding="utf-8"):
    line = line.rstrip("\n")
    if not line.strip() or line.startswith("#"): continue
    title, self_k, *pairs = line.split("\t")
    lst = []
    for p in pairs:
        k, rx = p.split("~", 1)
        assert k in E, (title, k)
        lst.append((k, rx))
    T[title] = (self_k, lst)

ASP_LABEL = dict(KT.ASPECTS)
# 어디에나 나오는 말이라 다른 주제와 잇지 않는 대상 개념 (잇으면 의미 없는 선만 늘어난다)
LOCAL = set("food er exercise stress therapy school parentmind pain cost surgery recur homecare daycare xray eyetest ultrasound timing admit contagion cold gene severe".split())
MAXE, MAXC = 2, 3

def aspects_of(q):
    out = []
    for k, rx in KT.ASPECT_RULES:
        if rx.search(q) and k not in out:
            out.append(k)
    return out or ["basic"]

def plan(t):
    cfg = T.get(t["title"])
    if not cfg: return None
    self_k, lst = cfg
    rx = [(k, re.compile(r)) for k, r in lst]
    keys, cs = [], []
    def idx(key):
        if key not in keys: keys.append(key)
        return keys.index(key)
    for it in t["items"]:
        q = it["q"]
        es = [k for k, r in rx if r.search(q)][:MAXE]
        if not es:
            es = [k for k, r in rx if r.search(it.get("sec") or "")][:1]
        asp = aspects_of(q)[: (1 if es else 2)]
        cs.append([idx("e:" + k) for k in es] + [idx("a:" + a) for a in asp][: MAXC - len(es)])
    return self_k, keys, cs

def label(key, lang):
    kind, k = key.split(":", 1)
    return E[k][lang] if kind == "e" else ASP_LABEL[k][lang]

def main():
    ko = json.load(open(os.path.join(KM, "ko.json")))
    plans = [[plan(t) for t in c["topics"]] for c in ko["chapters"]]
    for lang in LANGS:
        p = os.path.join(KM, lang + ".json"); d = json.load(open(p))
        for ci, c in enumerate(d["chapters"]):
            for ti, t in enumerate(c["topics"]):
                for x in ("cn", "self"): t.pop(x, None)
                for it in t["items"]: it.pop("c", None)
                pl = plans[ci][ti]
                if not pl: continue
                self_k, keys, cs = pl
                t["self"] = self_k
                t["cn"] = [dict({"k": k[2:] if k[0] == "e" else "a_" + k[2:], "t": label(k, lang)}, **({"x": 1} if k[0] == "e" and k[2:] not in LOCAL else {})) for k in keys]
                for it, h in zip(t["items"], cs):
                    if h: it["c"] = h
        json.dump(d, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    use = collections.defaultdict(list)
    for ci, c in enumerate(ko["chapters"]):
        for ti, t in enumerate(c["topics"]):
            pl = plans[ci][ti]
            if not pl:
                print("!! 개념 없음:", t["title"]); continue
            self_k, keys, cs = pl
            for k in keys:
                if k[0] == "e" and k[2:] not in LOCAL: use[k[2:]].append(t["title"])
            if "-s" in sys.argv:
                edges = sum(1 for h in cs if len(h) > 1)
                print("%-24s 개념 %2d  다리 %2d/%d" % (t["title"][:16], len(keys), edges, len(cs)))
    selfs = {v[0]: k for k, v in T.items()}
    cross = {k: v for k, v in use.items() if len(v) > 1 or (k in selfs and selfs[k] not in v)}
    print("주제끼리 잇는 개념:", len(cross))
    if "-v" in sys.argv:
        for k, v in sorted(cross.items(), key=lambda x: -len(x[1])):
            print("  ", E[k]["ko"], "→", ", ".join(v) + (" ⇢ " + selfs[k] if k in selfs and selfs[k] not in v else ""))

if __name__ == "__main__":
    main()
