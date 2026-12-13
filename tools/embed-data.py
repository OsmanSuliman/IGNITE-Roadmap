#!/usr/bin/env python3
"""يتحقق من public/data.json ثم ينسخه داخل public/index.html كنسخة احتياطية مدمجة.

الاستخدام:
  python3 tools/embed-data.py            # تحقق + تحديث النسخة المدمجة
  python3 tools/embed-data.py --check    # تحقق فقط (يستخدمه الـ CI)
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "public" / "data.json"
HTML = ROOT / "public" / "index.html"
HEX = re.compile(r"^#[0-9a-fA-F]{3,8}$")
TOK = re.compile(r"^[pc][1-3]$")


def s(x):
    return isinstance(x, str) and x != ""


def validate(d):
    err = []
    if not isinstance(d, dict) or d.get("schema") != 1:
        return ["schema يجب أن يساوي 1"]
    deps = d.get("departments")
    pages = d.get("pages")
    if not isinstance(deps, list) or not deps:
        err.append("departments: قائمة فارغة أو غير موجودة")
        deps = []
    if not isinstance(pages, dict):
        err.append("pages: غير موجود")
        pages = {}
    ids = set()
    for i, x in enumerate(deps):
        w = f"departments[{i}]"
        if not (isinstance(x, dict) and s(x.get("id")) and s(x.get("name")) and s(x.get("en"))):
            err.append(f"{w}: يلزم id و name و en")
            continue
        if x["id"] in ids:
            err.append(f"{w}: id مكرر ({x['id']})")
        ids.add(x["id"])
        for c in ("a", "b"):
            if not (s(x.get(c)) and HEX.match(x[c])):
                err.append(f"{w}.{c}: لون hex غير صالح")
        if x.get("page") and x["page"] not in pages:
            err.append(f"{w}: page '{x['page']}' غير موجودة في pages")
    OPT = ("org", "h1", "h1em", "h1post", "lead", "note", "label",
           "chanTitle", "chanSub", "skillsTitle", "skillsSub")

    def opt(x):
        return x is None or isinstance(x, str)

    def check_app(i, w):
        if not (isinstance(i, dict) and s(i.get("name")) and opt(i.get("size")) and opt(i.get("note"))):
            err.append(f"{w}: يلزم name (و size/note نصوص)")
            return
        for b, v in enumerate(i.get("variants") or []):
            if not (isinstance(v, dict) and s(v.get("label")) and opt(v.get("size")) and opt(v.get("note"))):
                err.append(f"{w}.variants[{b}]: يلزم label")
        lk = i.get("link")
        if lk is not None and not (isinstance(lk, dict) and s(lk.get("url")) and re.match(r"^https?://", lk["url"], re.I) and opt(lk.get("label"))):
            err.append(f"{w}.link: يلزم url يبدأ بـ http(s)")

    for k, p in pages.items():
        w = f"pages.{k}"
        if not isinstance(p, dict):
            err.append(f"{w}: يجب أن تكون كائناً")
            continue
        for f in OPT:
            if not opt(p.get(f)):
                err.append(f"{w}.{f}: يجب أن يكون نصاً")
        phases, groups = p.get("phases"), p.get("groups")
        if isinstance(phases, list) and phases:
            for a, ph in enumerate(phases):
                pw = f"{w}.phases[{a}]"
                if not (s(ph.get("t")) and TOK.match(str(ph.get("k"))) and TOK.match(str(ph.get("c")))):
                    err.append(f"{pw}: يلزم t و k (p1..p3) و c (c1..c3)")
                items = ph.get("items")
                if not isinstance(items, list) or not items:
                    err.append(f"{pw}.items: مطلوبة")
                    continue
                for b, it in enumerate(items):
                    if not (isinstance(it, dict) and s(it.get("title")) and isinstance(it.get("desc"), str)):
                        err.append(f"{pw}.items[{b}]: يلزم title و desc")
                    elif not opt(it.get("track")):
                        err.append(f"{pw}.items[{b}].track: يجب أن يكون نصاً")
        elif isinstance(groups, list) and groups:
            for a, g in enumerate(groups):
                gw = f"{w}.groups[{a}]"
                if not (s(g.get("t")) and TOK.match(str(g.get("k"))) and TOK.match(str(g.get("c")))):
                    err.append(f"{gw}: يلزم t و k (p1..p3) و c (c1..c3)")
                items = g.get("items")
                if not isinstance(items, list) or not items:
                    err.append(f"{gw}.items: مطلوبة")
                    continue
                for b, it in enumerate(items):
                    check_app(it, f"{gw}.items[{b}]")
        else:
            err.append(f"{w}: يلزم phases (كورسات) أو groups (تطبيقات)")
        for b, sk in enumerate(p.get("skills") or []):
            if not (s(sk.get("title")) and isinstance(sk.get("desc"), str) and TOK.match(str(sk.get("c")))):
                err.append(f"{w}.skills[{b}]: يلزم title و desc و c")
        for b, ch in enumerate(p.get("channels") or []):
            if not (s(ch.get("name")) and s(ch.get("handle"))):
                err.append(f"{w}.channels[{b}]: يلزم name و handle")
    return err


def main():
    try:
        d = json.loads(DATA.read_text(encoding="utf-8"))
    except Exception as e:
        sys.exit(f"✗ data.json ليس JSON صالحاً: {e}")
    err = validate(d)
    if err:
        print("✗ مشاكل في data.json:")
        for e in err:
            print("  -", e)
        sys.exit(1)
    print("✓ data.json صالح")
    if "--check" in sys.argv:
        return
    blob = (json.dumps(d, ensure_ascii=False, indent=1)
            .replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))
    html = HTML.read_text(encoding="utf-8")
    pat = re.compile(r"(/\*DATA:START\*/\n)var DEFAULT_DATA=.*?;(\n/\*DATA:END\*/)", re.S)
    if len(pat.findall(html)) != 1:
        sys.exit("✗ لم أجد علامات DATA:START / DATA:END في index.html")
    new = pat.sub(lambda m: m.group(1) + "var DEFAULT_DATA=" + blob + ";" + m.group(2), html)
    if new == html:
        print("= النسخة المدمجة محدّثة بالفعل")
    else:
        HTML.write_text(new, encoding="utf-8")
        print("✓ تم تحديث النسخة المدمجة في index.html")


if __name__ == "__main__":
    main()
