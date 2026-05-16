# Native Speaking Coach

一个可分享的 Codex 英语口语练习 Skill。

## 作用

它把每次练习当作一次完整口语训练，而非单纯改英文。Skill 会根据输入选择模式，生成修改版、native 风格版本，并把值得复习的表达整理为 TSV 笔记。

## 三种模式

1. 随机单词演讲
   系统从词库抽一个词，让使用者围绕该词做约 60 秒英文表达。

2. 自由表达润色
   使用者直接输入英文内容，Skill 会纠正语法、搭配和表达问题，并改成更自然的 native speaker 口语表达。

3. 辩论练习
   系统随机出议题并分配正方或反方，用于练习 60 秒观点表达。

## TSV 表达笔记

每次练习后，Skill 会严格对照使用者的原始表达和 refined native 版本，筛选出说得还不够自然、但值得复习的表达。

这些笔记不是普通词汇表，而是根据个人表达差距生成的复习材料。TSV 只有两列：

```tsv
expression	中文释义
run on empty	精力耗尽
come across as confident	显得自信
```

## 笔记保存

- 提供 Google Sheets 链接时，Skill 可把 TSV 笔记写入表格。
- 提供 Google Docs、腾讯文档或其他链接时，Skill 会保留本地 TSV 记录，并标明目标链接。
- 未提供链接时，Skill 仍会输出 TSV 笔记。

## 安装

把 `native-speaking-coach` 文件夹放到本地 Codex skills 目录：

```bash
cp -R native-speaking-coach ~/.codex/skills/
```

使用者可复制 `native-speaking-coach/assets/user_config.example.json` 为 `user_config.json`，填入自己的笔记链接、学习目标和水平信息。也可在对话中直接提供这些信息。

## 文件结构

```text
native-speaking-coach/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── assets/
│   ├── user_config.example.json
│   └── word_bank.tsv
└── scripts/
    ├── append_notes_to_sheet.py
    └── pick_prompt_word.py
```
