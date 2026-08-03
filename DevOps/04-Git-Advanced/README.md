# Module 04 — Git Advanced for DevOps

## Learning Objectives
- Master branching strategies used in professional teams
- Understand Git workflows (GitFlow, Trunk-Based)
- Use Git hooks for automation
- Handle complex Git scenarios (rebase, cherry-pick, bisect)
- Understand monorepos and submodules

> **You know Git basics.** This module takes you from "git add, commit, push" to managing code delivery pipelines.

---

## 4.1 Branching Strategies

### GitFlow
```
main (production)
  │
  ├── develop (integration branch)
  │     │
  │     ├── feature/user-auth ──→ merge to develop
  │     ├── feature/payment ──→ merge to develop
  │     │
  │     └── release/v1.2.0 (freeze features, fix bugs)
  │           │
  │           └──→ merge to main (tag v1.2.0) AND back to develop
  │
  └── hotfix/critical-bug ──→ merge to main AND develop
```

**Best for:** Large teams, scheduled releases, multiple versions

### Trunk-Based Development
```
main ─────●──●──●──●──●──●──●──●──●──→
          │     │        │     │
          └─┐   └─┐      └─┐   └─┐
     short-lived feature branches (< 1 day)
```

**Best for:** Small teams, continuous deployment, fast iteration

### GitHub Flow (Simple)
```
main ────────────────────────────────────→
  │                          │
  └── feature-branch ──PR──→┘
       (develop, push, PR, review, merge)
```

**Best for:** Open source, smaller teams, simple projects

### Which to Choose?
| Factor | GitFlow | Trunk-Based | GitHub Flow |
|--------|---------|-------------|-------------|
| Team size | Large | Any | Small-Medium |
| Release cycle | Scheduled | Continuous | Continuous |
| Complexity | High | Low | Low |
| CI/CD maturity | Any | High required | Medium |

---

## 4.2 Advanced Git Commands

### Interactive Rebase
```bash
# Rewrite last 3 commits
git rebase -i HEAD~3

# Options in the editor:
# pick   = keep commit
# reword = change commit message
# squash = combine with previous commit
# drop   = remove commit
# edit   = pause to amend

# Example: Squash 3 messy commits into 1 clean one
pick abc1234 Add user model
squash def5678 Fix typo in user model
squash ghi9012 Add validation to user model
# Results in one clean commit: "Add user model with validation"
```

### Cherry-Pick
```bash
# Apply a specific commit from another branch
git cherry-pick abc1234

# Cherry-pick without committing (stage changes only)
git cherry-pick --no-commit abc1234

# Use case: You fixed a bug on develop, need it on main NOW
git checkout main
git cherry-pick <bugfix-commit-hash>
```

### Git Bisect (Find Bug-Introducing Commit)
```bash
# Start bisect
git bisect start

# Mark current (broken) as bad
git bisect bad

# Mark a known good commit
git bisect good v1.0.0

# Git checks out a middle commit — you test it
# Then mark it:
git bisect good    # or
git bisect bad

# Repeat until Git finds the exact commit
# When done:
git bisect reset

# Automated bisect with a test script
git bisect start
git bisect bad HEAD
git bisect good v1.0.0
git bisect run npm test
```

### Stashing
```bash
git stash                    # Save uncommitted changes
git stash list               # View all stashes
git stash pop                # Apply latest stash and remove it
git stash apply stash@{2}    # Apply specific stash (keep it)
git stash drop stash@{0}     # Delete a stash
git stash branch new-branch  # Create branch from stash
```

### Git Reflog (Undo Almost Anything)
```bash
# View history of HEAD movements
git reflog

# Recover a "lost" commit (after reset, rebase, etc.)
git reflog
# Find the commit hash
git checkout <hash>
# Or reset to it
git reset --hard <hash>
```

---

## 4.3 Git Hooks

Git hooks are scripts that run automatically at certain points in the Git workflow.

### Client-Side Hooks
```
.git/hooks/
├── pre-commit       # Before commit — lint, format, test
├── commit-msg       # After writing commit msg — validate format
├── pre-push         # Before push — run full test suite
├── post-commit      # After commit — notifications
└── post-merge       # After merge — install dependencies
```

### Example: pre-commit Hook
```bash
#!/bin/bash
# .git/hooks/pre-commit

echo "Running pre-commit checks..."

# Run linter
npm run lint
if [ $? -ne 0 ]; then
    echo "Lint failed. Fix errors before committing."
    exit 1
fi

# Run tests
npm test
if [ $? -ne 0 ]; then
    echo "Tests failed. Fix tests before committing."
    exit 1
fi

echo "All checks passed!"
exit 0
```

### Example: commit-msg Hook (Conventional Commits)
```bash
#!/bin/bash
# .git/hooks/commit-msg

COMMIT_MSG=$(cat "$1")
PATTERN="^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .{1,50}"

if ! echo "$COMMIT_MSG" | grep -qE "$PATTERN"; then
    echo "Invalid commit message format!"
    echo "Expected: type(scope): description"
    echo "Examples:"
    echo "  feat(auth): add login endpoint"
    echo "  fix(api): handle null user response"
    echo "  docs: update README"
    exit 1
fi
```

### Husky (Popular for Node.js Projects)
```bash
# Install Husky
npm install husky --save-dev
npx husky init

# Add pre-commit hook
echo "npm test" > .husky/pre-commit

# Add commit-msg hook with commitlint
npm install @commitlint/cli @commitlint/config-conventional --save-dev
echo "npx commitlint --edit \$1" > .husky/commit-msg
```

---

## 4.4 Git for CI/CD

### Tagging Releases
```bash
# Create annotated tag
git tag -a v1.0.0 -m "Release version 1.0.0"

# Push tags
git push origin v1.0.0
git push origin --tags       # Push all tags

# List tags
git tag -l "v1.*"

# Delete tag
git tag -d v1.0.0            # Local
git push origin :v1.0.0      # Remote
```

### Semantic Versioning
```
v MAJOR.MINOR.PATCH
  │     │     │
  │     │     └── Bug fixes (backward compatible)
  │     └──────── New features (backward compatible)
  └────────────── Breaking changes

Examples:
v1.0.0 → v1.0.1  (patch: bug fix)
v1.0.1 → v1.1.0  (minor: new feature)
v1.1.0 → v2.0.0  (major: breaking change)
```

### Conventional Commits
```
feat: add user authentication
fix: resolve memory leak in websocket handler
docs: update API documentation
style: format code with prettier
refactor: extract email service from user controller
test: add integration tests for payment flow
chore: update dependencies
ci: add staging deployment workflow

Breaking change:
feat!: change API response format
```

---

## 4.5 Merge Strategies

### Merge Commit (Default)
```bash
git merge feature-branch
# Creates a merge commit preserving full history
# Good for: feature branches where history matters
```

### Squash Merge
```bash
git merge --squash feature-branch
git commit -m "feat: add user authentication"
# Combines all commits into one
# Good for: messy feature branches
```

### Rebase and Merge
```bash
git checkout feature-branch
git rebase main
git checkout main
git merge feature-branch    # Fast-forward
# Replays commits on top of main — linear history
# Good for: clean, linear commit history
```

### When to Use What
| Strategy | History | When to Use |
|----------|---------|-------------|
| Merge commit | Preserves branches | Default, feature branches |
| Squash | Single commit | Messy branches, small features |
| Rebase | Linear | Clean history preference |

---

## 4.6 Git Worktrees

```bash
# Work on multiple branches simultaneously without stashing
git worktree add ../hotfix-branch hotfix/urgent-fix
cd ../hotfix-branch
# Make changes, commit
cd ../main-project
git worktree remove ../hotfix-branch
```

---

## 4.7 Monorepos vs Multi-Repos

### Monorepo
```
my-company/
├── packages/
│   ├── frontend/        (React app)
│   ├── backend/         (Express API)
│   ├── shared/          (Shared utilities)
│   └── mobile/          (React Native)
├── infrastructure/      (Terraform, Ansible)
├── .github/workflows/   (Shared CI/CD)
└── package.json         (Workspace root)
```

### Multi-Repo
```
my-company/frontend     → separate repo
my-company/backend      → separate repo
my-company/shared       → separate repo
my-company/infra        → separate repo
```

| Aspect | Monorepo | Multi-Repo |
|--------|----------|------------|
| Code sharing | Easy | Requires packages/publishing |
| CI/CD | Complex (selective builds) | Simple per-repo |
| Dependency management | Unified | Independent |
| Team autonomy | Less | More |
| Tools | Nx, Turborepo, Lerna | Standard Git |

---

## Hands-On Labs

### Lab 1: Branching Strategy Practice
1. Create a repo with GitFlow branches (main, develop, feature, release, hotfix)
2. Simulate a full release cycle
3. Practice creating and merging each branch type

### Lab 2: Git Hooks
1. Set up a pre-commit hook that runs `npm test`
2. Set up a commit-msg hook enforcing conventional commits
3. Test that bad commits are rejected

### Lab 3: Git Bisect
1. Create a repo with 20+ commits
2. Introduce a "bug" in one of the middle commits
3. Use `git bisect` to find the bug-introducing commit

### Lab 4: Complex Merge Scenarios
1. Create a merge conflict scenario
2. Resolve it using different strategies (merge, rebase, squash)
3. Compare the resulting Git histories

---

## Quiz

1. What's the difference between GitFlow and Trunk-Based Development?
2. When would you use `git cherry-pick`?
3. How does `git bisect` find a bug?
4. What is a pre-commit hook used for?
5. Explain semantic versioning with an example

---

**Previous: [03 — Networking ←](../03-Networking/README.md) | Next: [05 — Docker →](../05-Docker/README.md)**
