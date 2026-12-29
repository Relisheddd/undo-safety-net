# undo-safety-net

A small beginner-friendly Claude Code skill for keeping a way back before changes and choosing a safe recovery path afterward. It covers Claude Code's `/rewind` menu, a cautious Git check, and what neither can recover.

## Who it's for

New Claude Code users, people new to Git, or anyone asking “How do I undo what Claude just changed?” It is a practical safety checklist, not a Git course.

## Install

Copy the entire `undo-safety-net` folder into `~/.claude/skills/`. The result should be `~/.claude/skills/undo-safety-net/SKILL.md`. Invoke `/undo-safety-net` or ask Claude how to make a safe restore point. If the new skill does not appear, run `/reload-skills`.

## Examples

- “Before you edit these files, help me make a safe restore point.”
- “Claude changed the wrong file. Show me what changed and help me undo it without losing my work.”
- “I don't know Git. What does `/rewind` restore, and what should I check first?”

## Limits

- `/rewind` is a session-level recovery tool, not a permanent backup or replacement for Git.
- Checkpoints do not cover every shell command, outside edit, or subagent change; a rewind can also overwrite later edits to a file Claude changed.
- Git does not include ignored files by default, and untracked files need separate care.
- The skill deliberately asks before destructive recovery commands. It cannot guarantee recovery if there is no backup or restore point.
