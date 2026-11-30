#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描站内正文，抽出标准号与名称，生成 tools/std-registry.json。

用法：
  /usr/bin/python3 tools/_build_std_registry.py
每次站点新增带标准号的内容后跑一次；同一标准号自动合并（查重）。
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = re.compile(r"(GB/T|FZ/T|GB|ISO|AATCC|ASTM|EN|JIS)\s?(\d{3,5}(?:\.\d+)?)(?:[-—](\d{4}))?")
# 名称只认紧跟在标准号后面的《…》，避免抓到邻近别的标准的名字
NAME = re.compile(r"(?:GB/T|FZ/T|GB|ISO|AATCC|ASTM|EN|JIS)\s?\d{3,5}(?:\.\d+)?(?:[-—]\d{4})?\s*[《（(]?\s*《([^》]{2,40})》")

FILES = (glob.glob(os.path.join(ROOT, "book", "ch*.html"))
         + glob.glob(os.path.join(ROOT, "daily", "*.html"))
         + glob.glob(os.path.join(ROOT, "news", "*.html"))
         + glob.glob(os.path.join(ROOT, "articles", "*.html")))


def strip(html):
    t = re.sub(r"<script[\s\S]*?</script>", " ", html)
    t = re.sub(r"<style[\s\S]*?</style>", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t)


def main():
    rec = {}
    for f in FILES:
        text = strip(open(f, encoding="utf-8", errors="ignore").read())
        for m in CODE.finditer(text):
            base = "%s %s" % (m.group(1), m.group(2))
            year = m.group(3)
            r = rec.setdefault(base, {"code": base, "names": {}, "pages": set()})
            if year:
                r["code"] = "%s-%s" % (base, year)
            r["pages"].add(os.path.basename(f))
            for nm in NAME.findall(text[m.start():m.end() + 40]):
                nm = re.sub(r"\s+", "", nm)
                r["names"][nm] = r["names"].get(nm, 0) + 1

    out = []
    for base, r in rec.items():
        name = max(r["names"], key=r["names"].get) if r["names"] else ""
        out.append({"code": r["code"], "name": name, "pages": sorted(r["pages"])[:4]})
    out.sort(key=lambda x: x["code"].replace("/", ""))

    dst = os.path.join(ROOT, "tools", "std-registry.json")
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=0)
    print("标准 %d 条 -> %s" % (len(out), dst))


if __name__ == "__main__":
    main()
