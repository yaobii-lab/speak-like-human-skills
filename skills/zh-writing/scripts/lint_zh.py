"""检查中文文档和长文里大模型常带出来的词和句子结构。

用法：python3 lint_zh.py [--mode doc|long] <file ...>   或   echo "文字" | python3 lint_zh.py

词表和参照数值来自 references/fingerprints.md：LLM 回复（Claude Code 对话样本，约 89 万字）
对比少数派 2019–2022 年的推荐文章（约 436 万字）和知乎 2023 年以前的高赞回答（约 2063 万字）。
命中不等于错，是提醒你回头看一眼。代码块和行内代码不检查。

Creator: yaobii-lab <https://github.com/yaobii-lab>
"""
import re, sys

# 词 → 可以怎么说。倍数是 LLM 回复（Claude Code 对话样本，约 89 万字）相对少数派的出现率（斜杠后是相对知乎）。
STRONG = {
    "判据": ("350x / 142x", "标准、依据"),
    "跑通": ("196x / 204x", "说清楚验证了什么：能打开、测试通过、实际用过一次"),
    "拍板": ("182x / 82x", "决定、定下来"),
    "兜底": ("53x / 30x", "出问题时怎么办、保底"),
    "长出": ("36x / 14x", "说清楚是怎么产生的"),
    "收口": ("33x / 53x", "收尾、定稿、结束"),
    "照实": ("29x / 19x", "如实、直接"),
    "链路": ("27x / 81x", "流程，或者把这一串步骤写出来"),
    "锚点": ("20x / 16x", "参照、依据"),
    "接住": ("18x / 23x", "回应、处理"),
    "口径": ("14x / 4x", "说法、统计方式"),
    "钩子": ("11x / 17x", "代码里的 hook 可以保留，其余换成具体说法"),
    "闭环": ("8x / 31x", "说清楚哪一步的结果回到了哪一步"),
    "对齐": ("5x / 31x", "确认一致、商量好"),
    "底色": ("8x / 16x", "基调，或者直接说是什么"),
    "摊开": ("8x / 11x", "展开说、列出来"),
}
MILD = {
    "补上": "补充、加上", "对上": "一致、对应", "顺手": "顺便，或者删掉",
    "落地": "做出来、开始用", "沉淀": "记下来、整理成", "颗粒度": "细致程度",
    "不只是": "看后面是不是又在拔高", "边界": "范围",
}
DEICTIC = re.compile(r"那(?:条|份|版|套|场|张|轮|层|边|处|行)(?![个些样么])")

# 每万字。参照：少数派 / 知乎。条件句只在偏多时提醒，原因和转折只在偏少时提醒。
BASE = {
    "条件句「……时，」": (r"(?:时|的时候)，", 10.4, 9.1, "多"),
    "「如果」": (r"如果", 15.1, 12.7, "多"),
    "「因为」": (r"因为", 8.9, 13.6, "少"),
    "「但」": (r"但", 24.8, 27.6, "少"),
    "「虽然」「不过」": (r"虽然|不过", 9.9, 8.2, "少"),
}
CLAUSES = (2.87, 3.28)


def strip_code(t):
    t = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
    return re.sub(r"`[^`\n]*`", "X", t)


def words(lines, mode):
    out = []
    for i, line in enumerate(lines, 1):
        hits = [f"{w}（{r}，可以写 {s}）" for w, (r, s) in STRONG.items() if w in line]
        hits += [f"{w}（偏多，可以写 {s}）" for w, s in MILD.items() if w in line]
        hits += [f"「{m}」（读的人得记得上文才知道指什么，写出名字）" for m in DEICTIC.findall(line)]
        if mode == "long" and "「" in line:
            hits.append("「」（长文里引号多用“”）")
        if hits:
            out.append(f"  {i}: {line.strip()[:70]}\n      → {'；'.join(hits)}")
    return out


def prose(text):
    """只留成段的正文：去掉 frontmatter、标题、表格、引用块、列表和代码。清单条目短是正常的。"""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    return "\n".join(l for l in text.split("\n") if not re.match(r"\s*(#|\||>|---|[-*+] |\d+[.、] )", l))


def structure(text):
    text = prose(text)
    n = len(re.findall(r"[一-鿿]", text))
    if n < 300:
        return ["  字数太少，不看结构"]
    out = []
    for name, (pat, a, b, warn) in BASE.items():
        r = len(re.findall(pat, text)) / n * 1e4
        lo, hi = min(a, b), max(a, b)
        flag = "  ← 偏多" if warn == "多" and r > hi * 2 else "  ← 偏少" if warn == "少" and r < lo / 2 else ""
        out.append(f"  {name:12} {r:5.1f}/万字   参照 {a} / {b}{flag}")
    sents = [s for s in re.split(r"[。！？\n]", text) if len(re.findall(r"[一-鿿]", s)) > 3]
    c = sum(len(re.split(r"[，；：]", s)) for s in sents) / len(sents)
    out.append(f"  每句分句数      {c:5.2f}        参照 {CLAUSES[0]} / {CLAUSES[1]}" + ("  ← 句子切得太碎" if c < CLAUSES[0] - 0.4 else ""))
    return out


def rule_runs(lines):
    """一段里连着三句以上都是「条件，动作」，读起来像条款清单。"""
    out = []
    for i, line in enumerate(lines, 1):
        sents = [s for s in re.split(r"[。！？]", line) if s.strip()]
        run = best = 0
        for s in sents:
            run = run + 1 if re.search(r"(?:时|的时候|如果[^，]*)，|，[^，]{0,3}就", s) else 0
            best = max(best, run)
        if best >= 3:
            out.append(f"  {i}: {line.strip()[:70]}\n      → 连着 {best} 句都是条件句，补上原因、例外，或者合并")
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    mode = "doc"
    if args[:1] == ["--mode"]:
        mode, args = args[1], args[2:]
    sources = [(p, open(p, encoding="utf-8").read()) for p in args] or [("stdin", sys.stdin.read())]
    for name, raw in sources:
        text = strip_code(raw)
        lines = text.split("\n")
        print(f"== {name}（{'文档' if mode == 'doc' else '长文'}模式）")
        w = words(lines, mode)
        print("词：" + ("\n" + "\n".join(w) if w else "没有命中"))
        r = rule_runs(lines)
        if r:
            print("条款式段落：\n" + "\n".join(r))
        print("结构：\n" + "\n".join(structure(text)))
