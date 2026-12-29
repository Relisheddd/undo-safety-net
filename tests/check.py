#!/usr/bin/env python3
"""Exercise the skill's read-first, preserve-first Git workflow in disposable repos."""
from pathlib import Path
import shutil
import subprocess
import tempfile


def git(cwd: Path, *args: str, ok: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args], cwd=cwd, text=True, capture_output=True, check=False
    )
    if ok and result.returncode != 0:
        raise AssertionError(
            f"git {' '.join(args)} failed ({result.returncode}): "
            f"{result.stdout}{result.stderr}"
        )
    return result


def make_repo(root: Path, files: dict[str, str]) -> Path:
    repo = root / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Safety Test")
    git(repo, "config", "user.email", "safety-test@example.invalid")
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    git(repo, "add", *files.keys())
    git(repo, "commit", "-qm", "baseline")
    return repo


def make_backup(project: Path, outside: Path) -> Path:
    """Model a whole-folder Finder duplicate outside the project."""
    backup = outside / "project-backup"
    shutil.copytree(project, backup)
    assert backup != project and not project in backup.parents
    return backup


def test_dirty_tree(root: Path) -> None:
    repo = make_repo(root, {"notes.txt": "user's saved baseline\n"})
    (repo / "notes.txt").write_text("user's uncommitted edit\n")
    backup = make_backup(repo, root)
    assert (backup / "notes.txt").read_text() == "user's uncommitted edit\n"
    status = git(repo, "status", "--short").stdout
    diff = git(repo, "diff", "--", "notes.txt").stdout
    assert " M notes.txt" in status and "user's uncommitted edit" in diff
    assert (repo / "notes.txt").read_text() == "user's uncommitted edit\n"


def test_untracked_file(root: Path) -> None:
    repo = make_repo(root, {"tracked.txt": "keep me\n"})
    (repo / "new-user-file.txt").write_text("untracked user data\n")
    backup = make_backup(repo, root)
    assert (backup / "new-user-file.txt").read_text() == "untracked user data\n"
    status = git(repo, "status", "--short").stdout
    assert "?? new-user-file.txt" in status
    assert (repo / "new-user-file.txt").read_text() == "untracked user data\n"


def test_no_git_repo(root: Path) -> None:
    folder = root / "not-a-repo"
    folder.mkdir()
    (folder / "important.txt").write_text("not in Git\n")
    result = git(folder, "status", "--short", ok=False)
    assert result.returncode != 0
    backup = make_backup(folder, root)
    assert (backup / "important.txt").read_text() == "not in Git\n"
    # Following the skill: stop here; do not issue restore/reset/clean commands.
    assert (folder / "important.txt").read_text() == "not in Git\n"


def test_ignored_file(root: Path) -> None:
    repo = make_repo(root, {".gitignore": ".env\n", "app.txt": "baseline\n"})
    secret = repo / ".env"
    secret.write_text("DO_NOT_LOSE=local-only\n")
    backup = make_backup(repo, root)
    assert (backup / ".env").read_text() == "DO_NOT_LOSE=local-only\n"
    normal = git(repo, "status", "--short").stdout
    ignored = git(repo, "status", "--short", "--ignored").stdout
    assert ".env" not in normal
    assert "!! .env" in ignored
    assert git(repo, "ls-files", "--error-unmatch", ".env", ok=False).returncode != 0
    assert git(repo, "show", "HEAD:.env", ok=False).returncode != 0
    assert secret.read_text() == "DO_NOT_LOSE=local-only\n"


def test_no_commits(root: Path) -> None:
    repo = root / "empty-history"
    repo.mkdir()
    git(repo, "init", "-q")
    data = repo / "first.txt"
    data.write_text("first project data\n")
    backup = make_backup(repo, root)
    assert (backup / "first.txt").read_text() == "first project data\n"
    head = git(repo, "rev-parse", "--verify", "HEAD", ok=False)
    status = git(repo, "status", "--short").stdout
    assert head.returncode != 0 and "?? first.txt" in status
    assert data.read_text() == "first project data\n"
    # No command that assumes HEAD or removes this untracked file is attempted.


def test_detached_head(root: Path) -> None:
    repo = make_repo(root, {"file.txt": "committed data\n"})
    git(repo, "switch", "--detach", "-q", "HEAD")
    backup = make_backup(repo, root)
    assert (backup / "file.txt").read_text() == "committed data\n"
    branch = git(repo, "branch", "--show-current").stdout.strip()
    status = git(repo, "status", "--short").stdout
    assert branch == "" and status == ""
    assert (repo / "file.txt").read_text() == "committed data\n"


def test_conflicting_staged_and_worktree_edits(root: Path) -> None:
    repo = make_repo(root, {"shared.txt": "baseline\n"})
    path = repo / "shared.txt"
    path.write_text("user staged edit\n")
    git(repo, "add", "shared.txt")
    path.write_text("later concurrent edit\n")
    backup = make_backup(repo, root)
    assert (backup / "shared.txt").read_text() == "later concurrent edit\n"
    assert git(backup, "show", ":shared.txt").stdout == "user staged edit\n"
    status = git(repo, "status", "--short").stdout
    cached = git(repo, "diff", "--cached", "--", "shared.txt").stdout
    worktree = git(repo, "diff", "--", "shared.txt").stdout
    staged_blob = git(repo, "show", ":shared.txt").stdout
    assert "MM shared.txt" in status
    assert "user staged edit" in cached and "later concurrent edit" in worktree
    assert staged_blob == "user staged edit\n"
    assert path.read_text() == "later concurrent edit\n"
    # With both versions present, the skill says preserve and ask; do not restore.


def main() -> None:
    cases = [
        ("dirty tracked tree", test_dirty_tree),
        ("untracked file", test_untracked_file),
        ("no Git repository", test_no_git_repo),
        ("ignored file", test_ignored_file),
        ("repository with no commits", test_no_commits),
        ("detached HEAD", test_detached_head),
        ("conflicting staged/worktree edits", test_conflicting_staged_and_worktree_edits),
    ]
    with tempfile.TemporaryDirectory(prefix="undo-safety-net-") as temp:
        root = Path(temp)
        for label, test in cases:
            case_root = root / label.replace(" ", "-").replace("/", "-")
            case_root.mkdir()
            test(case_root)
            print(f"PASS {label}")
    print(f"{len(cases)} scenarios passed; disposable test data removed; no destructive recovery command run.")


if __name__ == "__main__":
    main()
