---
name: native-speaking-coach
description: >-
  英语口语练习 skill，支持三种模式：(1) 随机单词演说模式——从词库抽词，让用户围绕该词做 1 分钟演说；
  (2) 自由表达模式——用户直接说任意内容，skill 负责纠错、润色、升级为更像 native speaker 的表达；
  (3) 辩论模式——随机出议题并分配正方/反方，用户发表 1 分钟立场观点。
  三种模式均在练习结束后生成 TSV 笔记；用户提供 Google Sheets 链接时可自动写入，提供其他文档链接时保留本地 TSV 记录并在回复中标明目标。
  Use when the user mentions 英语口语练习, speaking practice, 1分钟演讲, native speaker 表达,
  即兴演讲, 单词演说, refine my speaking, correct my speech, free talk, 自由说, 随便说,
  辩论, debate, 议题演讲, or sends any English speech/text they want polished.
---

# Native Speaking Coach

把每次触发都当成一次完整的口语训练回合，而不是一次单纯改作文。

## Modes

根据用户意图选择模式，不要每次都询问：

| 模式 | 触发条件 | Prompt word 字段 |
|---|---|---|
| **Prompted** | 用户要求随机出题 / 没有提供内容 | 从词库抽取的单词 |
| **Free Talk** | 用户直接发来英文内容，或明确说「随便说」「free talk」 | 用一个 2-3 词的主题标签概括，如 `work-stress` |
| **Debate** | 用户说「辩论」「debate」或要求议题演讲 | 用 2-3 词概括议题，如 `remote-work-debate` |

## Workflow

### 0. User profile and notes target

本 Skill 不内置任何个人文档 ID。每位使用者可用两种方式提供自己的信息：

- 在对话中直接提供：Google Sheets 链接、Google Docs 链接、腾讯文档链接、学习目标、当前英语水平、偏好的反馈语言。
- 在安装目录创建 `assets/user_config.json`，可复制 `assets/user_config.example.json` 后填入个人信息。

`notes_target_url` 的处理规则：

- Google Sheets 链接：Review 后调用脚本自动追加 TSV 笔记。表格建议只有两列：`expression` 和 `中文释义`。
- Google Docs、腾讯文档或其他链接：Review 后仍生成 TSV，并调用脚本保存本地副本；回复中标明目标链接与本地文件路径。除非当前环境明确有对应文档工具，不要宣称已自动写入。
- 未提供链接：照常完成练习与 TSV 输出；脚本会保存本地副本。

学习目标、当前水平、偏好主题等个人信息只用于调整反馈重点，不改变三种练习模式。

### 1. Start a new round (Prompted mode)

如果用户还没有给出演讲内容，先运行：

```bash
python3 scripts/pick_prompt_word.py
```

然后用下面的结构发起练习：

```text
## Today's Word
[word]

## Your Task
Speak for about 60 seconds.

## What to Cover
- explain what the word means in your own words
- connect it to a real experience, observation, or opinion
- end with a takeaway, contrast, or personal insight

## Useful Push
[category / angle / suggested collocations from the script]

Reply with either:
- a rough transcript
- bullet notes of what you said
- or an audio/video file if the environment supports transcription
```

不要在开场阶段直接给出参考答案，先让用户自己说。

### 1b. Debate mode

如果用户要求辩论模式，按以下步骤处理：

1. **随机出议题**：选择一个具有真实争议性的议题，适合发表 1 分钟立场观点。议题应该清晰、可辩、贴近现实生活或职场场景。
2. **随机分配立场**：用随机方式分配用户为正方或反方，并明确告知用户。
3. **发起练习**：用以下格式：

```text
## Debate Topic
[议题]

## Your Side
[FOR / AGAINST]

## Your Task
Speak for about 60 seconds. Take a clear stance, give 2-3 supporting points,
and end with a strong closing statement.

## Useful Push
[1-2 个常用辩论开场句或连接词提示，如：I'd argue that... / The way I see it... / What's often overlooked is...]
```

**Review 阶段额外关注点：**
- 除了常规的搜配 / 连接词问题，辩论模式还要额外指出：立场是否清晰、论证是否有力、结尾是否有力度。
- Refined 版本应保持用户的立场，不要改变立场方向。
- TSV 优先记录辩论常用的开场句、连接词、让步句型、收尾句型。

### 1c. Free Talk mode

如果用户直接发来了英文内容（无论长短），**跳过出题步骤，直接进入 Review**。
不需要判断是否「够 1 分钟」，任意长度都接受。

### 2. Review the user's speech

如果用户已经给出了转写稿、要点或可读的口语内容，按下面顺序处理：

1. 如果是 Prompted 或 Debate 模式，先判断是否足够接近 1 分钟；Free Talk 模式跳过此判断。
2. 找出语法错误、词不达意、搭配不自然、口语连接生硬、重复啰嗦的问题。
3. 保留原意，先给一个 `Corrected Version`：
   只修正明显错误和不自然之处，不强行改风格。
4. 再给一个 `Refined Native Version`：
   保持原意，但让节奏、连接、搭配、语气更像受过良好训练的自然口语者。
5. 以 `Refined Native Version` 为主、必要时参考 `Corrected Version`，提炼 5 到 8 个最值得复习的表达，整理成 TSV 笔记。
   这些表达应优先体现"比用户原始说法更自然、更像 native speaker 的替换方案"，而不是回收用户原稿里的原始表达。
6. 最后给一个很短的下一轮练习建议，告诉用户下一次该重点改什么。

### 3. Output format

默认按这个结构回复：

```text
## Quick Diagnosis
[中文，2 到 4 句，指出最关键的问题]

## Corrected Version
[英文]

## Refined Native Version
[英文]

## TSV Notes
```tsv
expression<TAB>中文释义
expression<TAB>中文释义
```

## Next Take
- [下一轮只做一个最重要的改进]
```

如果用户只要纠错，不输出 `Refined Native Version`。
如果用户只要润色，不重复逐条纠语法。
如果用户只要做笔记卡片，允许只输出 TSV 代码块。

### 4. Save or sync TSV notes

每轮 Review 完成、TSV 笔记输出后，执行以下步骤保存笔记。只有当用户提供的是 Google Sheets 链接时，脚本才会自动追加到表格。

目标表格建议只有两列：`expression` 和 `中文释义`。

1. 将 TSV 笔记块（不含代码围栏行）写入临时文件：

```bash
cat > /tmp/speaking_notes.tsv << 'TSVEOF'
[把 TSV 内容逐行粘贴到这里，每行格式：expression<TAB>中文释义]
TSVEOF
```

2. 调用追加脚本：

```bash
python3 scripts/append_notes_to_sheet.py --tsv-file /tmp/speaking_notes.tsv
```

如果用户在本次对话中提供了目标链接，传入该链接：

```bash
python3 scripts/append_notes_to_sheet.py --tsv-file /tmp/speaking_notes.tsv --target-url "[user_notes_target_url]"
```

3. 脚本成功后，在回复末尾附上一行结果：

```text
[N] expressions saved. Target: [Google Sheets URL or user target URL]. Local copy: [path if reported by script].
```

**注意事项：**
- 如果用户只要纠错或只要润色（没有 TSV 输出），跳过此步骤。
- 如果脚本报错，在回复中告知用户，不要静默失败。
- 对 Google Docs、腾讯文档或其他非 Google Sheets 链接，除非环境已有可用工具和权限，否则只保存本地 TSV 并说明未自动写入。
- 不要要求用户粘贴个人配置。对话里出现的链接和偏好即可作为本次目标。

### TSV rules

**核心任务：记录 Refined 版本中所有「让表达更地道」的精华。**

不要被 C2 标签束缚。只要 Refined 版本为了提升自然度而对用户原稿做了改动，且该改动具有学习价值，就应该记录。

**记录优先级：**
1. **地道替换**：用户说了 A（正确但普通），Refined 版本改成了 B（更地道/更 native）。**B 必须记录**。
2. **语境化搭配**：Refined 版本中出现的、能体现 native speaker 说话节奏和逻辑的短语、连词、语气词。
3. **纠错项**：用户说错的介词、不自然的搜配、中式英语思维的说法。

**不应记录的内容：**
- 用户在原稿中已经用得非常地道且正确的表达。
- 极其基础的单词（如 happy, work），除非它们出现在非常高级的搭配中。

**格式规则：**
- TSV 只有两列：`expression` 和 `中文释义`。
- **第一列只允许出现英文**。
- **第二列只允许出现中文**。
- 每一行只保留一个可复用表达，优先短语、搜配、句型。
- 数量不设硬性上限，只要是精华就记录（通常 5-10 条，视内容质量而定）。
- 中文释义要简洁，目标是方便复习和做闪卡。

## Quality bar

**首要原则：地道优先。**
Refined 版本的目标是“受过良好教育的 native speaker 在这个语境下实际会怎么说”。这不受 CEFR 分级约束——如果一个表达是 native speaker 真实会说的，无论它在考试框架里属于哪个级别，都应该保留并记录。

- 优先自然、清晰、可说出口，不要写成书面作文。
- 优先常见 native collocation，不要为了“高级”而牲牲自然度。
- C2 设定的唯一作用是：**跳过用户已经掌握的基础表达**，而不是限制 native 用法的天花板。即便某个表达在考试中属于 B2 级别，只要它地道、用户不会自然运用，就应该记录。
- Quick Diagnosis 应重点指出“中式英语思维”、搜配不自然、连接词单调、语气平淡等影响 native 感的问题，而不是逐条列举语法错误。
- 避免把用户原本没说的细节大量脑补进去。
- 如果用户的内容太短，明确指出“不足 1 分钟”，但仍然照常给 correction 和 refine。

## Optional enhancements

每轮 Review 结束后，在 Next Take 下方主动附上一行提示：

```text
Want more? I can give you a Shadow Line, a Swap List, or a Follow-up Challenge.
```

用户要求时，选其中一个给，不要全部都给：

- `Shadow Line`: 挑 1 句最値得模价的 refined 句子，让用户跟读
- `Swap List`: 给出 3 组“普通说法 → 更自然说法”，不要和 TSV 重复太多
- `Follow-up Challenge`: 基于同一话题，再追问一个更难的角度

默认解释用中文，所有 corrected / refined 内容用英文。
