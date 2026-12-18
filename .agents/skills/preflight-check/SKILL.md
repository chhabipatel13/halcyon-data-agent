---
name: preflight-check
description: Check the repo is safe and ready to publish on GitHub before the student pushes it. Use when the student says "preflight", "ready to push", "check before GitHub", or reaches HANDBOOK.md section 5. Reports only; the student runs git commands themselves.
---

# Preflight check before GitHub

Run these checks and report each as PASS or FIX, with the exact fix command when needed.
Never open or print `.env`. Never run `git add`, `git commit` or `git push`.

1. **Secrets ignored**: `git check-ignore .env` must print `.env`. If not, `.gitignore` is broken.
2. **Secrets not staged**: `git status --porcelain` must not list `.env`. If `.env` was ever staged,
   tell the student to run `git rm --cached .env`.
3. **No keys in tracked files**: run `git grep -nE "sk-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{20,}"`.
   It must print nothing. If it prints anything, show the file name only (not the key) and tell the
   student to delete the key from that file AND revoke it on the provider's website.
4. **Tests**: `uv run pytest` passes (Stage 5 may fail if the student skipped the stretch; say so).
5. **Code guide**: `CODE_GUIDE.md` exists.
6. **Size**: `git count-objects -vH` shows the repo is small (under 5 MB). Nothing in `.venv/` is tracked.

Finish with: "All clear. Follow HANDBOOK.md section 5 to upload from VS Code." or the list of fixes.
