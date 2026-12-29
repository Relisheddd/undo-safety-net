---
name: undo-safety-net
description: Use when a beginner or new Claude Code user needs a safe restore point, wants to undo Claude's edits, or needs basic Git recovery.
---

# Keep a way back before changes

1. **Look first.** In the project folder, run `git status --short`. If it says this is not a Git repository, stop using Git recovery commands. If it lists changes, treat them as the user's work until they say otherwise.
2. **Keep a separate backup.** Before risky work, copy the whole project folder with your file manager (Finder on macOS) into a new, uniquely named location outside the project; never replace an existing backup. Do this especially if the tree is dirty or there is no Git repo. Verify that key changed, untracked, and ignored files are in the copy; a folder copy is not a guaranteed snapshot of linked or inaccessible data.
3. **Use a Git restore point when appropriate.** A clean repo's current commit is already a restore point. To save new work, stage only paths the user reviewed (`git add path/to/file`) and commit them (`git commit -m "Before Claude task"`). Never stage everything blindly; check for secrets and unrelated files first. If there are no commits yet, do not assume `HEAD` exists.
4. **Know the checkpoint limit.** Claude Code makes a checkpoint for each prompt that starts a turn. In the session, `/rewind` (also `/undo`) opens the rewind menu; choose a prompt and read the options. `Restore code` restores code while keeping the conversation; `Restore code and conversation` restores both. `Never mind` cancels. The code options appear only when there are tracked checkpoint changes.
5. **Inspect before Git recovery.** Run `git status --short`, `git diff`, and, if needed, `git diff --cached`. Read the exact file changes before deciding what to keep. A file not tracked by Git (for example, a new untracked file) is not recovered by `git restore`.
6. **Ask before discarding anything.** Never run `git restore`, `git reset`, `git clean`, `git checkout`, `git stash pop`, `rm`, or overwrite/delete a backup unless the user explicitly confirms after you show the exact target and what will be lost. Prefer making a backup and reviewing the diff; do not infer permission from “undo it.”

## What the safety nets do not cover

- Checkpoints miss files changed only by Bash; they can rewind Bash changes to a file Claude's file-editing tools already changed in the conversation.
- Rewinding a file Claude edited can discard later edits from the user or another session. Copy that file first if those edits matter.
- Rewinds may skip symlinks and hard links. Edits to other files by most subagents may also remain; inspect Git status afterward.
- Git's ordinary status and commits do not include ignored files. Back up `.env`, ignored data, and other important files separately; never publish their contents.
- Checkpoint snapshots are not permanent history. Use a project backup or Git for durable recovery.

After any rewind or recovery, run `git status --short` and inspect the files. If the result is uncertain, stop and preserve the current folder and backup; ask before trying another recovery command.
