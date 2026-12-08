# claude-skills

Claude skills by Vishnu Menon. Each folder is one skill.

| Folder | What it does |
|---|---|
| `paper-to-code-notes` | Turns a research paper (PDF or arXiv link) into notes you can implement from: symbol table, shape-annotated code for each equation, full training setup, what the paper leaves out, a small-scale plan and a build order with checks. |
| `dsa-interview-coach` | Gives company-style DSA problems (OA or interview format), runs your code against a hidden test suite checked against a brute force, and gives hints one level at a time or the full solution. |

## Install

Claude Code:

```
/plugin marketplace add vishnumenon0807-ux/claude-skills
/plugin install paper-to-code-notes@vishnu-skills
/plugin install dsa-interview-coach@vishnu-skills
```

Claude app: zip one skill folder (for example `dsa-interview-coach`) and upload it under Settings > Capabilities > Skills.

Manual: copy a skill folder into `~/.claude/skills/`.

## Layout

```
claude-skills/
  .claude-plugin/marketplace.json
  paper-to-code-notes/
    SKILL.md
  dsa-interview-coach/
    SKILL.md
    scripts/judge.py
```

The DSA judge (`dsa-interview-coach/scripts/judge.py`) supports C++, C, Python, Java and JavaScript.
