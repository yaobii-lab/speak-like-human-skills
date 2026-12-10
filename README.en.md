<p align="center"><a href="README.md">简体中文</a> / English</p>

<h1 align="center">speak-like-human-skills</h1>

<p align="center">Two complementary Agent Skills that help LLMs write like people: cut defensive disclaimers from rules and copy, and fix Chinese AI-ese words and fragmented sentence structures.</p>

<p align="center"><a href="#skills">Included Skills</a> · <a href="#examples">Before &amp; After</a> · <a href="#quick-start">Quick Start</a> · <a href="#files">Repository Layout</a></p>

AI-written rules and Chinese prose usually feel off for two separate reasons: defensive hedging that pads every rule with disclaimers and pre-emptive excuses, and Chinese text packed with model-favorite buzzwords plus strings of short conditional clauses that read like unnumbered legal terms. This repository bundles two Agent Skills that address each layer directly.

<a id="skills"></a>

## Included Skills

| Skill | Scope | Method |
| --- | --- | --- |
| [**anti-defensive**](skills/anti-defensive/SKILL.md) | Defensive phrasing in rules, prompts, proposals, UI copy, and tests | Remove hedging and excuses that do not help readers decide or act; keep concrete triggers, consequences, and confirmation rules for irreversible actions |
| [**zh-writing**](skills/zh-writing/SKILL.md) | Chinese documents (prompts, PRDs, specs, reports) and long-form posts | Compare against pre-ChatGPT human corpora and curated non-fiction samples, paired with the offline `lint_zh.py` script for lexical and structural checks |

When drafting `CLAUDE.md`, `SKILL.md`, a proposal, or a Chinese status report, run `anti-defensive` to strip unnecessary disclaimers first, then run `zh-writing` to make the Chinese sentences read naturally.

<a id="examples"></a>

## Before & After

### 1. Cutting Defensive Wording (`anti-defensive`)

**Before**

> NEVER execute high-risk actions without confirmation! You MUST ALWAYS report token usage honestly. I cannot guarantee a token cap—if you cannot enforce it, just state it transparently.

**After**

> Before starting a major, high-cost, long-running, or delegated task, share the expected deliverable, rough cost/time, stop point, and any open questions; handle routine tasks directly. For irreversible actions such as deleting data, payments, external sends, or production deploys, confirm the plan before running.

Prompt wording leaks straight into downstream outputs. Replacing shouty prohibitions and hedging with concrete triggers and actions makes the operating scope clearer.

### 2. Rewriting Clause-List Chinese (`zh-writing`)

Swapping out AI buzzwords alone rarely fixes awkward Chinese when a paragraph is stacked with `When X, do Y` rules that omit causes and exceptions.

**Before (original Chinese)**

> 方向还在讨论时，原型和草图单独保存；用户交给我执行后再改正式产物。聊到新方向时，我记着原来在问什么，和用户一起判断要不要继续。做完后告诉用户结果；有影响使用的问题，一起说清楚。

**After (rewritten Chinese)**

> 这些原型只是拿来讨论的，我会另外存放，等定了方向再去改正式的文件。聊着聊着岔到别的话题很常见，这不要紧，不过我得记着最开始在聊什么，到合适的时候问一句要不要回去。事情做完了要告诉用户结果，如果还有会影响使用的问题没解决，也要一起说，不能只报好消息。

Putting reasons, transitions, and exceptions back into the sentences makes the paragraph longer by a few words, while turning a rigid checklist into readable prose.

### 3. Real `lint_zh.py` Output

`zh-writing` ships a zero-dependency Python script calibrated against pre-ChatGPT human writing (4.36M characters from sspai + 20.63M characters from Zhihu) compared with an 890k-character Claude Code dialogue corpus.

Run:

```bash
python3 -I skills/zh-writing/scripts/lint_zh.py --mode doc draft.md
```

Actual output on a typical AI-drafted Chinese spec:

```text
== stdin（文档模式）
词：
  1: 方向还在讨论时，原型和草图单独保存。聊到新方向时，先对齐判据，等你拍板后再收口。流程跑通后，把整个链路沉淀下来，确保出问题时有兜底方案。
      → 判据（350x / 142x，可以写 标准、依据）；跑通（196x / 204x，可以写 说清楚验证了什么：能打开、测试通过、实际用过一次）；拍板（182x / 82x，可以写 决定、定下来）；兜底（53x / 30x，可以写 出问题时怎么办、保底）；收口（33x / 53x，可以写 收尾、定稿、结束）；链路（27x / 81x，可以写 流程，或者把这一串步骤写出来）；对齐（5x / 31x，可以写 确认一致、商量好）；沉淀（偏多，可以写 记下来、整理成）
  3: 开发任务开始时，先确认那份文档的口径。修改核心配置时，直接说明风险范围。测试通过时，把结果同步到主流程里。遇到异常时，先照实说明问题，再安排
      → 照实（29x / 19x，可以写 如实、直接）；口径（14x / 4x，可以写 说法、统计方式）；「那份」（读的人得记得上文才知道指什么，写出名字）
条款式段落：
  3: 开发任务开始时，先确认那份文档的口径。修改核心配置时，直接说明风险范围。测试通过时，把结果同步到主流程里。遇到异常时，先照实说明问题，再安排
      → 连着 4 句都是条件句，补上原因、例外，或者合并
结构：
  条件句「……时，」    332.2/万字   参照 10.4 / 9.1  ← 偏多
  「如果」          66.4/万字   参照 15.1 / 12.7  ← 偏多
  「因为」           0.0/万字   参照 8.9 / 13.6  ← 偏少
  「但」            0.0/万字   参照 24.8 / 27.6  ← 偏少
  「虽然」「不过」       0.0/万字   参照 9.9 / 8.2  ← 偏少
  每句分句数       2.64        参照 2.87 / 3.28
```

Hits are prompts to review, not hard lint errors. The script uses only the Python standard library.

<a id="quick-start"></a>

## Quick Start

### Install via CLI

Install both skills globally with one command:

```bash
npx skills add yaobii-lab/speak-like-human-skills -g
```

### Or hand the repo to your agent

Send the [repository link](https://github.com/yaobii-lab/speak-like-human-skills) to Claude Code, Codex, Antigravity, or another agent that supports Agent Skills, and ask it to install both skills and read `skills/anti-defensive/SKILL.md` and `skills/zh-writing/SKILL.md`.

### Usage

Both skills activate when drafting or revising rules, proposals, docs, or Chinese long-form posts. You can also call them explicitly:

> Run an anti-defensive pass on this AGENTS.md: cut unnecessary excuses and keep the conditions that affect risk and next steps.

> Revise this Chinese PRD in zh-writing doc mode—run lint_zh.py first, then turn the clause-list paragraphs into natural Chinese.

<a id="files"></a>

## Repository Layout

```text
speak-like-human-skills/
├── README.md
├── README.en.md
├── LICENSE
└── skills/
    ├── anti-defensive/
    │   ├── SKILL.md                    # Anti-defensive review workflow (Chinese)
    │   ├── references/after-draft.md   # Revision patterns, observations, external references
    │   └── test-prompts.json           # Eval cases preserving real boundaries
    └── zh-writing/
        ├── SKILL.md                    # Chinese writing workflow (doc / long modes)
        ├── scripts/lint_zh.py          # Offline lexicon & sentence-structure checker (stdlib only)
        └── references/
            ├── fingerprints.md         # Corpus stats: Claude Code sample vs sspai / Zhihu
            ├── rewrites.md             # Real before/after rewrites & coined-word issues
            ├── samples-doc.md          # Curated doc excerpts (sspai, LatePost, Li Songwei, Guokr)
            └── samples-long.md         # Curated long-form excerpts (Guokr, The Type, Noon Story)
```

## License

[MIT](LICENSE)
