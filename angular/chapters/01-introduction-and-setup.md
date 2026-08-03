# Chapter 01: Introduction & Setup

## What is Angular?

Angular is a **full-fledged framework** built by Google for building single-page applications. Unlike React (which is a library focused on the view layer), Angular is an opinionated, batteries-included framework that provides:

- Component architecture
- Dependency injection
- Routing
- Forms handling
- HTTP client
- Testing utilities
- Build tooling (CLI)

### Angular vs React — The Big Picture

| Aspect | React | Angular |
|--------|-------|---------|
| Type | Library | Framework |
| Language | JavaScript/JSX | TypeScript (mandatory) |
| DOM | Virtual DOM | Real DOM + Change Detection |
| Data Binding | One-way (by default) | Two-way + One-way |
| State | useState, external libs | Services, Signals, NgRx |
| CLI | create-react-app / Vite | Angular CLI (`ng`) |
| Styling | CSS Modules, styled-components | Component-scoped CSS (built-in) |
| Learning Curve | Moderate | Steeper (but you have React knowledge!) |

---

## 1.1 Installing Angular CLI

Angular has a powerful CLI that scaffolds projects, generates components, services, etc.

```bash
# Install Angular CLI globally
npm install -g @angular/cli

# Verify installation
ng version
```

### React Equivalent
```bash
# React equivalent would be:
npm create vite@latest my-app -- --template react-ts
# or
npx create-react-app my-app --template typescript
```

---

## 1.2 Creating a New Project

```bash
# Create a new Angular project
ng new my-first-app

# You'll be asked:
# ? Which stylesheet format? → CSS (choose CSS for now)
# ? Do you want to enable Server-Side Rendering? → No (for now)
# ? Would you like to use standalone components? → Yes

# Navigate into the project
cd my-first-app

# Start the development server
ng serve
# App runs at http://localhost:4200
```

### React Equivalent
```bash
npm create vite@latest my-first-app -- --template react-ts
cd my-first-app
npm install
npm run dev
# App runs at http://localhost:5173
```

---

## 1.3 Project Structure Deep Dive

```
my-first-app/
├── src/
│   ├── app/
│   │   ├── app.component.ts        ← Root component (logic)
│   │   ├── app.component.html      ← Root component (template)
│   │   ├── app.component.css       ← Root component (styles)
│   │   ├── app.component.spec.ts   ← Root component (tests)
│   │   ├── app.config.ts           ← App configuration
│   │   └── app.routes.ts           ← Route definitions
│   ├── assets/                      ← Static assets
│   ├── index.html                   ← Main HTML file
│   ├── main.ts                      ← App entry point
│   └── styles.css                   ← Global styles
├── angular.json                     ← Angular CLI configuration
├── tsconfig.json                    ← TypeScript configuration
├── package.json                     ← Dependencies
└── ...
```

### React Equivalent Structure
```
my-first-app/
├── src/
│   ├── App.tsx          ← Root component (logic + template in one file)
│   ├── App.css          ← Root component styles
│   ├── main.tsx         ← App entry point
│   └── ...
├── index.html
├── vite.config.ts
├── tsconfig.json
├── package.json
└── ...
```

**Key Difference:** In React, a component is typically ONE file (JSX combines logic + template). In Angular, a component is usually THREE files: `.ts` (logic), `.html` (template), `.css` (styles). You can also use inline templates/styles.

---

## 1.4 Understanding the Entry Point

### Angular — `main.ts`
```typescript
// src/main.ts
import { bootstrapApplication } from '@angular/platform-browser';
import { appConfig } from './app/app.config';
import { AppComponent } from './app/app.component';

bootstrapApplication(AppComponent, appConfig)
  .catch((err) => console.error(err));
```

**What's happening:**
- `bootstrapApplication()` — Boots up the Angular app with a root component
- `AppComponent` — The root component (like `<App />` in React)
- `appConfig` — Configuration object (providers, routing, etc.)

### React Equivalent — `main.tsx`
```tsx
// src/main.tsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

---

## 1.5 The Root Component

### Angular — `app.component.ts`
```typescript
// src/app/app.component.ts
import { Component } from '@angular/core';

@Component({
  selector: 'app-root',           // HTML tag: <app-root></app-root>
  standalone: true,                // Standalone component (no NgModule needed)
  templateUrl: './app.component.html',  // Points to HTML template
  styleUrls: ['./app.component.css']    // Points to CSS file
})
export class AppComponent {
  title = 'my-first-app';         // Component property (like state)
}
```

### Angular — `app.component.html`
```html
<!-- src/app/app.component.html -->
<h1>Welcome to {{ title }}!</h1>
```

**Breaking it down:**
- `@Component()` — A **decorator** that tells Angular "this class is a component"
- `selector: 'app-root'` — The custom HTML tag for this component
- `standalone: true` — This component doesn't need an NgModule (modern Angular)
- `templateUrl` — Points to the HTML template file
- `styleUrls` — Points to the CSS file(s)
- `{{ title }}` — **Interpolation** (like `{title}` in JSX)

### React Equivalent — `App.tsx`
```tsx
// src/App.tsx
import './App.css';

function App() {
  const title = 'my-first-app';

  return (
    <h1>Welcome to {title}!</h1>
  );
}

export default App;
```

---

## 1.6 Angular CLI Commands You'll Use Daily

```bash
# Generate a new component
ng generate component components/header
# shorthand: ng g c components/header

# Generate a service
ng generate service services/user
# shorthand: ng g s services/user

# Generate a pipe
ng generate pipe pipes/capitalize

# Generate a guard
ng generate guard guards/auth

# Build for production
ng build

# Run tests
ng test

# Run linter
ng lint
```

### React Equivalent
React has no built-in CLI generator — you create files manually or use third-party tools.

```bash
# In React, you'd manually create:
mkdir src/components
touch src/components/Header.tsx
touch src/components/Header.css
```

**This is a huge advantage of Angular** — the CLI enforces consistent file structure and generates boilerplate for you.

---

## 1.7 TypeScript in Angular — Quick Primer

Angular uses TypeScript by default. As a React dev, you may have used TypeScript optionally. In Angular, it's mandatory and deeply integrated.

```typescript
// Interfaces (you already know these from TS with React)
interface User {
  id: number;
  name: string;
  email: string;
}

// Decorators (NEW concept — Angular uses these heavily)
// Decorators are functions that modify classes/properties
@Component({...})    // Makes a class a component
@Injectable({...})   // Makes a class a service
@Input()             // Marks a property as an input (like props)
@Output()            // Marks a property as an output (like callback props)

// Access modifiers in classes (Angular uses classes, not functions)
export class UserComponent {
  public name: string = 'John';     // Accessible everywhere
  private api: string = '/users';   // Only in this class
  protected count: number = 0;      // In this class + subclasses
}
```

### React Equivalent
```tsx
// React — functional approach
interface User {
  id: number;
  name: string;
  email: string;
}

// No decorators — React uses hooks and plain functions
function UserComponent() {
  const name = 'John';        // Just variables
  const api = '/users';       // No access modifiers
  const count = 0;

  return <div>{name}</div>;
}
```

**Key Takeaway:** Angular is class-based with decorators. React is function-based with hooks. The concepts map to each other — just different syntax.

---

## 1.8 Running Your First App

```bash
cd my-first-app
ng serve --open    # --open flag opens the browser automatically
```

Edit `src/app/app.component.html`:
```html
<h1>Hello, Angular! I'm a React developer learning something new.</h1>
<p>This was easier than I expected.</p>
```

Save the file — Angular's dev server has **hot module replacement** just like Vite, so the browser updates automatically.

---

## Summary

| Concept | React | Angular |
|---------|-------|---------|
| Project setup | `npm create vite@latest` | `ng new` |
| Dev server | `npm run dev` | `ng serve` |
| Component files | 1 file (JSX) | 3 files (TS + HTML + CSS) |
| Template syntax | JSX `{variable}` | HTML `{{ variable }}` |
| Component definition | Function | Class with `@Component` decorator |
| Scaffolding | Manual | CLI (`ng generate`) |
| TypeScript | Optional | Mandatory |

---

## Exercise

1. Install Angular CLI
2. Create a new project with `ng new hello-angular`
3. Modify `app.component.ts` — add a `name` property with your name
4. Display it in `app.component.html` using `{{ name }}`
5. Try `ng generate component components/greeting` — explore the generated files

**Next Chapter:** [Components & Templates →](02-components-and-templates.md)
