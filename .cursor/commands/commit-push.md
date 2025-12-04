---
description: Stage changed files, create a well-formed commit message, commit, and push to the current branch
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty). If the user provides a custom commit message or additional context, use it to enhance the commit message.

## Outline

1. **Check git status**: Verify we're in a git repository and on a valid branch
2. **Get changed files**: Identify all modified, added, and deleted files
3. **Stage changes**: Add all changed files to staging
4. **Analyze changes**: Review diffs to understand what was changed
5. **Generate commit message**: Create a well-formed commit message following conventional commit format
6. **Commit**: Create commit with the generated message
7. **Push**: Push to remote repository on current branch

## Execution Steps

### 1. Verify Git Repository and Branch

Use `run_terminal_cmd` to:
- Check if we're in a git repository: `git rev-parse --git-dir`
- Get current branch: `git branch --show-current`
- Verify branch exists and is valid
- Check if branch has upstream: `git rev-parse --abbrev-ref --symbolic-full-name @{u}`

If not in a git repo or on invalid branch, report error and exit.

### 2. Get Changed Files

Use `run_terminal_cmd` to:
- Get modified/added/deleted files: `git diff --name-only --diff-filter=ACMR`
- Get untracked files: `git ls-files --others --exclude-standard`
- Combine and analyze file list

### 3. Stage Changes

Use `run_terminal_cmd` to:
- Stage all changes: `git add -A`
- Verify staged files: `git diff --cached --name-only`

If no files staged, report "No changes to commit" and exit.

### 4. Analyze Changes for Commit Message

Use `run_terminal_cmd` to get:
- File statistics: `git diff --cached --numstat`
- File types changed: Extract extensions from file names
- Directory structure: Extract directories from file paths
- Diff summary: `git diff --cached --stat`

Review the actual changes using `read_file` or `grep` on key files to understand what was changed.

### 5. Generate Commit Message

**Commit Message Format** (Conventional Commits):
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type Detection** (analyze file paths and changes):
- `feat`: New features, new files in `src/`, new endpoints, new UI pages
- `fix`: Bug fixes, error handling improvements, error corrections
- `docs`: Documentation changes (README, comments, guides, markdown files)
- `style`: Formatting, CSS, UI styling (no logic changes)
- `refactor`: Code restructuring, renaming, cleanup without behavior change
- `test`: Test additions or changes
- `chore`: Build scripts, config files, dependencies, helper scripts
- `perf`: Performance improvements

**Scope Detection** (from directory structure):
- `api`: API routes, endpoints
- `ui`: UI templates, static files
- `services`: Service layer code
- `models`: Data models
- `scripts`: Helper scripts
- `docs`: Documentation
- `config`: Configuration files

**Subject Line Rules**:
- Use imperative mood ("Add feature" not "Added feature")
- First line max 72 characters (preferably ~50)
- No period at end
- Capitalize first letter
- Be specific and descriptive

**Body** (include if changes are complex or multiple):
- Explain what and why, not how
- Wrap at 72 characters
- Use bullet points for multiple changes
- List key files changed if helpful

**Footer** (optional):
- Reference issues: `Closes #123`
- Breaking changes: `BREAKING CHANGE: description`

### 6. Create Commit

Use `run_terminal_cmd` to:
- Create commit: `git commit -m "subject" -m "body"` (or use multi-line message)
- Verify commit created: `git log -1 --oneline`

### 7. Push to Remote

Use `run_terminal_cmd` to:
- Push to current branch: `git push` (if upstream exists)
- Or set upstream and push: `git push -u origin <branch>` (if no upstream)
- Verify push succeeded

## Implementation

Execute the following workflow using appropriate tools:

1. **Check prerequisites**:
   - Use `run_terminal_cmd` to verify git repository and branch
   - Check for uncommitted changes

2. **Stage all changes**:
   - Use `run_terminal_cmd` with `git add -A` to stage all changes
   - Verify files are staged

3. **Analyze staged changes**:
   - Use `run_terminal_cmd` to get git diff statistics
   - Use `grep` or `read_file` to review key changed files if needed
   - Determine change type (feat/fix/docs/etc.) from file paths and content
   - Identify scope (area of codebase affected) from directory structure
   - Count lines added/removed from git diff stats

4. **Generate commit message**:
   - Create well-formed commit message following conventional commit format
   - Use imperative mood for subject
   - Include body if changes are complex or multiple files affected
   - Add scope if clear from directory structure
   - Consider user input if provided for additional context

5. **Commit and push**:
   - Use `run_terminal_cmd` to create commit with generated message
   - Use `run_terminal_cmd` to push to remote repository
   - Report success/failure with commit hash and branch name

## Example Commit Messages

**Feature addition**:
```
feat(ui): Add calendar source management web UI

- Add sources list page with CRUD operations
- Add source form for adding/editing calendars
- Implement form validation and error handling
- Add CSS styling for improved UI appearance

Files changed: 5 files (src/api/routes/sources.py, src/ui/templates/*)
```

**Bug fix**:
```
fix(sync): Handle partial failures gracefully

When one calendar source fails, continue processing other sources
instead of failing the entire sync operation.

Fixes issue where single source failure prevented all calendars from syncing.
```

**Documentation**:
```
docs: Add family user guide and separate admin/family instructions

- Create FAMILY_USER_GUIDE.md for non-technical users
- Restructure README.md to separate admin setup from family usage
- Clarify that Google Cloud setup is one-time admin task
```

**Multiple changes**:
```
chore: Add Docker helper scripts and improve deployment docs

- Add scripts/ directory with start, stop, restart, logs, status scripts
- Update docker-compose.yml with health checks and better config
- Improve README with clearer Docker deployment instructions
- Add scripts/README.md with detailed script usage
```

## Error Handling

- If no changes detected: Report and exit gracefully
- If commit fails: Show error and don't push
- If push fails: Show error but commit is still created
- If not on a branch: Error with helpful message
- If remote not configured: Error with setup instructions

## Output

After successful commit and push, report:
- Commit hash
- Branch name
- Files changed count
- Commit message preview
- Push status

