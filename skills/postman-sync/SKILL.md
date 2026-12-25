---
name: postman-sync
description: Import a repo's Postman collection and environments into the user's Postman app (workspace) and keep them updated automatically after commits. Use when the user wants a collection "in my Postman", synced with code changes, or asks to update Postman after changing an API.
---

# postman-sync

Personal tooling in `~/claude_utilities` — never add sync scripts, hooks or state
files to project repos.

## One-time setup (per machine)

The user creates a Postman API key (Postman → avatar → Settings → API keys) and puts it in
`~/claude_utilities/.env` as `POSTMAN_API_KEY=...` (file is chmod 600). Ask the user
to do this themselves; don't ask them to paste the key into the chat. Verify with:

```bash
~/claude_utilities/bin/postman-sync --check
```

## Import / update a collection

```bash
~/claude_utilities/bin/postman-sync <repo>/path/collection.json \
  --env <repo>/path/Local.postman_environment.json --env <repo>/path/Dev.postman_environment.json
```
- First run creates the collection and environments in the personal "My Workspace"
  (`POSTMAN_WORKSPACE_ID` in the .env picks another); later runs update them. The Postman desktop
  app shows the change within seconds (same account).
- The collection in Postman is **replaced** by the repo version; environments are **merged**
  (existing values the user typed are kept, new variables added).
- State (Postman UIDs) is kept in `claude_utilities/state/postman/`.

## Keep it updated after commits

```bash
~/claude_utilities/bin/postman-hook <repo> <collection.json> [<collection.json> ...] --env <env.json> ... \
  [--mirror <qa-repo>/tests/api/<project_folder>]
~/claude_utilities/bin/postman-hook --remove <repo>
```
Writes `.git/hooks/post-commit` (untracked) that runs postman-sync (once per collection) when a
commit changes one of those files. List every collection when a repo has several (e.g. one per API). It refuses to overwrite a hook it didn't create. A failed sync never blocks a commit.

`--mirror` also copies the files into the QA repo (`bin/postman-mirror`): the user keeps Postman
collections next to their Playwright API tests in `<your-qa-repo>/tests/api/<project>/`.
It commits only that folder there, and pushes only if the QA repo had no other unpushed commits
(otherwise it commits locally and says so). It writes a README in the folder on first copy.

Example setup: an API repo (`<repo>/qa/postman/*`) → Postman workspace and
`PlayWrightQAAutomation/tests/api/<project>/`.

## When code changes

If the repo generates its collection (e.g. `qa/postman/build_collection.py`), add/adjust requests
there, regenerate, commit — the hook pushes it. If an API endpoint is added, update the collection
in the same change.
