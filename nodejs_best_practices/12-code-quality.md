# 12 — Code Quality & Standards

Consistent code is readable code. This section covers ESLint, Prettier, Git hooks, and commit conventions that keep your codebase clean as it grows.

---

## ESLint — Catch Bugs and Enforce Rules

ESLint finds problematic patterns and enforces coding standards.

```bash
npm install --save-dev eslint
npx eslint --init
```

### `.eslintrc.js`

```js
module.exports = {
  env: {
    node: true,
    es2021: true,
    jest: true,
  },
  extends: ['eslint:recommended'],
  parserOptions: {
    ecmaVersion: 'latest',
  },
  rules: {
    // Error prevention
    'no-unused-vars': ['warn', { argsIgnorePattern: '^_' }],
    'no-console': 'warn', // Use logger instead
    'no-return-await': 'error', // Unnecessary return await
    'require-await': 'error', // async function must use await

    // Code style
    'prefer-const': 'error', // Use const when variable is never reassigned
    'no-var': 'error', // Use let/const, never var
    'eqeqeq': ['error', 'always'], // Always use === and !==
    'curly': ['error', 'all'], // Always use braces for if/else/for/while

    // Best practices
    'no-throw-literal': 'error', // Only throw Error objects
    'no-param-reassign': 'warn', // Don't reassign function parameters
    'no-nested-ternary': 'error', // Avoid nested ? : ? :
  },
};
```

### `.eslintignore`

```
node_modules
logs
coverage
dist
```

### Key Rules Explained

**`no-console: warn`** — In production code, use your logger (`winston`/`pino`) instead of `console.log`. Console statements in code usually mean debugging leftovers.

**`no-return-await`** — `return await promise` is redundant. Just `return promise`.

```js
// BAD
async function getUser(id) {
  return await User.findById(id); // unnecessary await
}

// GOOD
async function getUser(id) {
  return User.findById(id);
}
```

**`eqeqeq`** — Always use strict equality.

```js
// BAD — loose equality has surprising behavior
if (value == null) { }   // matches null AND undefined
if (status == 200) { }   // "200" == 200 is true

// GOOD — explicit and predictable
if (value === null || value === undefined) { }
if (status === 200) { }
```

---

## Prettier — Automatic Code Formatting

Prettier handles formatting so you never argue about tabs vs spaces again.

```bash
npm install --save-dev prettier eslint-config-prettier
```

### `.prettierrc`

```json
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": true,
  "printWidth": 100,
  "tabWidth": 2,
  "endOfLine": "lf"
}
```

### `.prettierignore`

```
node_modules
logs
coverage
dist
package-lock.json
```

### Make ESLint and Prettier play nicely

Add `prettier` to your ESLint extends (it disables formatting rules that conflict):

```js
// .eslintrc.js
module.exports = {
  extends: [
    'eslint:recommended',
    'prettier', // Must be last — turns off ESLint formatting rules
  ],
};
```

Now ESLint handles logic rules, Prettier handles formatting. No conflicts.

---

## Husky + lint-staged — Pre-Commit Hooks

Automatically lint and format code before every commit. No more "fix lint" commits.

```bash
npm install --save-dev husky lint-staged
npx husky init
```

### `.husky/pre-commit`

```bash
#!/usr/bin/env sh
npx lint-staged
```

### `package.json` — lint-staged config

```json
{
  "lint-staged": {
    "*.js": [
      "eslint --fix",
      "prettier --write"
    ]
  }
}
```

### What happens on `git commit`:

1. Husky triggers the pre-commit hook
2. lint-staged runs ESLint and Prettier **only on staged files**
3. If ESLint finds unfixable errors, the commit is blocked
4. If everything passes, the formatted files are committed

This means every file that enters your repo is linted and formatted — guaranteed.

---

## Commit Message Convention (Conventional Commits)

Structured commit messages make your Git history readable and enable automated changelogs.

### Format

```
<type>(<scope>): <short description>

<optional body — explain WHY, not what>

<optional footer — breaking changes, issue references>
```

### Types

| Type | When to Use |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `style` | Formatting, semicolons (no code change) |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf` | Performance improvement |
| `test` | Adding or updating tests |
| `chore` | Build process, dependencies, configs |
| `ci` | CI/CD configuration changes |

### Examples

```
feat(auth): add refresh token rotation

Implement refresh token rotation to prevent token replay attacks.
Old refresh tokens are invalidated after use.

Closes #42

---

fix(user): prevent role escalation via update endpoint

Users could set role=admin through the PUT /users/:id endpoint.
Added role field stripping in the service layer.

---

chore(deps): update mongoose to v8.0.0

---

refactor(services): extract pagination logic into reusable plugin
```

### Enforcing Commit Messages with commitlint

```bash
npm install --save-dev @commitlint/cli @commitlint/config-conventional
```

### `commitlint.config.js`

```js
module.exports = {
  extends: ['@commitlint/config-conventional'],
};
```

### `.husky/commit-msg`

```bash
#!/usr/bin/env sh
npx commitlint --edit $1
```

Now commits with bad messages are blocked:

```bash
git commit -m "updated stuff"
# ✖ subject may not be empty
# ✖ type may not be empty

git commit -m "fix(auth): resolve token expiry bug"
# ✔ All good!
```

---

## `.editorconfig` — Consistent Editor Settings

Works across VS Code, WebStorm, Vim, etc. No "your file uses tabs, mine uses spaces" issues.

```ini
# .editorconfig
root = true

[*]
indent_style = space
indent_size = 2
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true

[*.md]
trim_trailing_whitespace = false
```

---

## Recommended VS Code Settings

### `.vscode/settings.json` (commit this to the repo)

```json
{
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": "explicit"
  },
  "eslint.validate": ["javascript"]
}
```

### `.vscode/extensions.json` (recommend extensions to teammates)

```json
{
  "recommendations": [
    "esbenp.prettier-vscode",
    "dbaeumer.vscode-eslint",
    "editorconfig.editorconfig"
  ]
}
```

---

## Project Naming Conventions

Keep naming consistent across the codebase:

| Thing | Convention | Example |
|-------|-----------|---------|
| Files | `camelCase` or `kebab-case` | `user.service.js`, `auth-middleware.js` |
| Variables | `camelCase` | `const userName = ...` |
| Constants | `UPPER_SNAKE_CASE` | `const MAX_RETRIES = 3` |
| Classes | `PascalCase` | `class ApiError extends Error` |
| Database collections | `lowercase plural` | `users`, `products` |
| Environment variables | `UPPER_SNAKE_CASE` | `JWT_SECRET`, `MONGODB_URI` |
| Route URLs | `kebab-case` | `/api/v1/order-items` |

Pick a convention and stick to it. Consistency matters more than which convention you choose.

---

## Complete Tool Setup Checklist

```bash
# Install everything
npm install --save-dev eslint prettier eslint-config-prettier husky lint-staged @commitlint/cli @commitlint/config-conventional

# Initialize Husky
npx husky init

# Create hook files
echo "npx lint-staged" > .husky/pre-commit
echo "npx commitlint --edit \$1" > .husky/commit-msg
```

### `package.json` additions

```json
{
  "scripts": {
    "lint": "eslint src/",
    "lint:fix": "eslint src/ --fix",
    "format": "prettier --write \"src/**/*.js\"",
    "format:check": "prettier --check \"src/**/*.js\""
  },
  "lint-staged": {
    "*.js": [
      "eslint --fix",
      "prettier --write"
    ]
  }
}
```

---

## Key Takeaways

1. **ESLint catches bugs** — `no-unused-vars`, `require-await`, `eqeqeq`
2. **Prettier formats code** — consistent style, zero arguments
3. **Husky + lint-staged** — enforce quality on every commit
4. **Conventional commits** — readable history, automated changelogs
5. **EditorConfig + VS Code settings** — consistent experience for every team member
6. **Pick conventions and document them** — consistency > personal preference
