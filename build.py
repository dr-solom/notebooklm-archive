#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد صفحات أرشيف نوت بوك.

الطريقة الوحيدة للتعديل: ضيف العنصر في data/items.json وبعدها شغّل:
    python3 build.py
هيكتب index.html وصفحة watch/<id>.html لكل عنصر.

حقول العنصر:
  id           معرّف قصير بالإنجليزي، بيبقى اسم صفحة المشاهدة watch/<id>.html
  kind         نوع العنصر بالعربي (فيديو / ملخص / خريطة / أسئلة ...)
  kind_badge   الاسم اللاتيني اللي يظهر في الشارة (Video Overview) — اختياري
  title        العنوان
  notebook     اسم الدفتر في نوت بوك (بيفصل الأقسام في الصفحة الرئيسية)
  date         التاريخ ISO
  date_label   التاريخ مكتوب بالعربي
  duration     المدة زي ما تظهر (7:31) — اختياري
  file         مسار الملف من جذر الموقع (videos/x.mp4) — اختياري
  poster       صورة الغلاف من جذر الموقع (posters/x.jpg) — اختياري
  size_label   الحجم (43.6 ميجا) — اختياري
  dims         الأبعاد (1280×720) — اختياري
  summary      سطر أو اتنين شرح
  note         ملاحظة تظهر تحت المشغل — اختياري
"""
import hashlib
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "items.json")

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#f6efdd">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{site}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{extra_meta}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400;700&family=Noto+Naskh+Arabic:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/style.css?v={cssv}">
</head>
<body>
<header>
  <div class="stamp">أرشيف</div>
  <a class="brand" href="{root}index.html">نوت بوك<small>{tagline}</small></a>
</header>
<div class="wrap">
"""

FOOT = """  <footer>{site} · {tagline}<br>كل اللي بيتعمل في نوت بوك بيتحفظ هنا، بعيد عن مواقع الشرح.</footer>
</div>
<div class="credit" dir="ltr">Made by Dr. Islam Al-Zuhairi</div>
</body>
</html>
"""


def css_version():
    with open(os.path.join(ROOT, "assets", "style.css"), "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()[:8]


def esc(text):
    return html.escape(text or "", quote=True)


def count_label(n):
    if n == 1:
        return "عنصر واحد"
    if n == 2:
        return "عنصرين"
    if 3 <= n <= 10:
        return "%d عناصر" % n
    return "%d عنصر" % n


def chips(item):
    out = []
    if item.get("kind_badge"):
        out.append('<span class="chip hot">%s</span>' % esc(item["kind_badge"]))
    if item.get("date_label"):
        out.append('<span class="chip">%s</span>' % esc(item["date_label"]))
    if item.get("duration"):
        out.append('<span class="chip" dir="ltr">%s</span>' % esc(item["duration"]))
    return '<div class="meta">%s</div>' % "".join(out)


def thumb(item, root=""):
    poster = item.get("poster")
    img = ('<img src="%s%s" alt="%s" loading="lazy">' % (root, esc(poster), esc(item["title"]))
           if poster else "")
    dur = ('<div class="dur">%s</div>' % esc(item["duration"])) if item.get("duration") else ""
    return ('<div class="thumb">%s<div class="play"><span>▶</span></div>%s</div>' % (img, dur))


def render_index(site, items):
    by_nb = {}
    order = []
    for it in items:
        nb = it.get("notebook", "دفاتر تانية")
        if nb not in by_nb:
            by_nb[nb] = []
            order.append(nb)
        by_nb[nb].append(it)

    sections = []
    for nb in order:
        group = by_nb[nb]
        cards = []
        for it in group:
            excerpt = ('<p class="excerpt">%s</p>' % esc(it["summary"])) if it.get("summary") else ""
            cards.append(
                '<a class="item" href="watch/%s.html">%s<div class="body"><h3>%s</h3>%s%s</div></a>'
                % (esc(it["id"]), thumb(it), esc(it["title"]), excerpt, chips(it))
            )
        sections.append(
            '<h2>دفتر %s <span class="count">%s</span></h2>\n  <div class="shelf">\n    %s\n  </div>'
            % (esc(nb), count_label(len(group)), "\n    ".join(cards))
        )

    if not sections:
        sections.append('<div class="empty">لسه مفيش حاجة محفوظة هنا. أول ما يطلع شغل من نوت بوك هيتحط في المكان ده.</div>')

    body = (
        '<div class="hero">\n'
        '    <h1>%s<span class="under"></span></h1>\n'
        '    <p class="lead">كل اللي بيطلع من نوت بوك — فيديوهات وملخصات وخرائط — محفوظ هنا في مكان واحد، '
        'بعيد خالص عن مواقع الشرح والكتب.</p>\n'
        '  </div>\n  '
    ) % esc(site["name"]) + "\n  ".join(sections) + "\n"

    desc = "أرشيف شغل NotebookLM: فيديوهات وملخصات وخرائط محفوظة في مكان واحد."
    head = HEAD.format(
        title=esc(site["name"] + " · " + site["tagline"]),
        desc=esc(desc),
        site=esc(site["name"]),
        tagline=esc(site["tagline"]),
        root="",
        cssv=css_version(),
        extra_meta="",
    )
    return head + body + FOOT.format(site=esc(site["name"]), tagline=esc(site["tagline"]))


def render_item(site, item):
    root = "../"
    og_img = ""
    if item.get("poster"):
        og_img = '<meta property="og:image" content="%s%s">\n' % (site["base_url"], esc(item["poster"]))
    head = HEAD.format(
        title=esc(item["title"] + " · " + site["name"]),
        desc=esc(item.get("summary") or item["title"]),
        site=esc(site["name"]),
        tagline=esc(site["tagline"]),
        root=root,
        cssv=css_version(),
        extra_meta=og_img,
    )

    rows = []
    for label, value in (
        ("الدفتر", item.get("notebook")),
        ("النوع", item.get("kind")),
        ("المدة", item.get("duration")),
        ("التاريخ", item.get("date_label")),
        ("الحجم", item.get("size_label")),
        ("الأبعاد", item.get("dims")),
    ):
        if value:
            rows.append("<dt>%s</dt><dd>%s</dd>" % (esc(label), esc(value)))

    player = ""
    if item.get("file"):
        poster_attr = (' poster="%s%s"' % (root, esc(item["poster"]))) if item.get("poster") else ""
        player = (
            '<div class="player">\n    <video controls playsinline preload="metadata"%s src="%s%s">'
            "المتصفح بتاعك مش بيدعم تشغيل الفيديو.</video>\n  </div>"
            % (poster_attr, root, esc(item["file"]))
        )

    note = ('<div class="note">%s</div>' % esc(item["note"])) if item.get("note") else ""
    summary = ('<p class="lead">%s</p>' % esc(item["summary"])) if item.get("summary") else ""

    body = (
        '  <div class="hero">\n'
        '    <h1>%s<span class="under"></span></h1>\n'
        "    %s\n"
        "    %s\n"
        "  </div>\n"
        "  %s\n"
        "  %s\n"
        '  <div class="info"><dl>%s</dl></div>\n'
        '  <a class="btn ghost" href="../index.html">رجوع للأرشيف</a>\n'
        % (esc(item["title"]), chips(item), summary, player, note, "".join(rows))
    )
    return head + body + FOOT.format(site=esc(site["name"]), tagline=esc(site["tagline"]))


def main():
    with open(DATA, encoding="utf-8") as fh:
        data = json.load(fh)
    site = data["site"]
    items = data["items"]

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_index(site, items))

    watch_dir = os.path.join(ROOT, "watch")
    os.makedirs(watch_dir, exist_ok=True)
    for it in items:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", it["id"]):
            raise SystemExit("id غير صالح: %r" % it["id"])
        with open(os.path.join(watch_dir, it["id"] + ".html"), "w", encoding="utf-8") as fh:
            fh.write(render_item(site, it))

    print("كتبت index.html و %d صفحة مشاهدة" % len(items))


if __name__ == "__main__":
    main()
