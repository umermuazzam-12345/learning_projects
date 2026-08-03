# Chapter 02: Components & Templates

Components are the building blocks of Angular apps — just like in React. But Angular components are structured differently.

---

## 2.1 Anatomy of an Angular Component

### Angular
```typescript
// src/app/components/greeting/greeting.component.ts
import { Component } from '@angular/core';

@Component({
  selector: 'app-greeting',              // The HTML tag name
  standalone: true,                       // No NgModule needed
  template: `
    <div class="greeting">
      <h2>Hello, {{ name }}!</h2>
      <p>You have {{ messageCount }} messages.</p>
    </div>
  `,
  styles: [`
    .greeting {
      padding: 20px;
      border: 1px solid #ccc;
      border-radius: 8px;
    }
    h2 { color: #333; }
  `]
})
export class GreetingComponent {
  name: string = 'Developer';
  messageCount: number = 5;
}
```

**Note:** Here we used inline `template` and `styles` instead of separate files. Both approaches work — use `templateUrl` and `styleUrls` for larger components.

### React Equivalent
```tsx
// src/components/Greeting.tsx
import './Greeting.css';

function Greeting() {
  const name: string = 'Developer';
  const messageCount: number = 5;

  return (
    <div className="greeting">
      <h2>Hello, {name}!</h2>
      <p>You have {messageCount} messages.</p>
    </div>
  );
}

export default Greeting;
```

---

## 2.2 Using a Component Inside Another

### Angular
```typescript
// app.component.ts — Parent
import { Component } from '@angular/core';
import { GreetingComponent } from './components/greeting/greeting.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [GreetingComponent],    // ← Must import components you use!
  template: `
    <h1>My App</h1>
    <app-greeting />
    <app-greeting />
  `
})
export class AppComponent {}
```

**Key Difference:** In Angular, you must explicitly `import` and list every component you use in the `imports` array. In React, you just import and use it in JSX.

### React Equivalent
```tsx
// App.tsx
import Greeting from './components/Greeting';

function App() {
  return (
    <div>
      <h1>My App</h1>
      <Greeting />
      <Greeting />
    </div>
  );
}
```

---

## 2.3 Generating Components with CLI

```bash
# Generate a component
ng generate component components/user-card
# Creates:
#   src/app/components/user-card/user-card.component.ts
#   src/app/components/user-card/user-card.component.html
#   src/app/components/user-card/user-card.component.css
#   src/app/components/user-card/user-card.component.spec.ts

# Generate with inline template and styles
ng g c components/badge --inline-template --inline-style

# Generate without test file
ng g c components/badge --skip-tests
```

---

## 2.4 Template Syntax — Angular vs JSX

### Displaying Variables (Interpolation)

#### Angular
```html
<h1>{{ title }}</h1>
<p>{{ user.name }}</p>
<p>{{ 2 + 2 }}</p>
<p>{{ isLoggedIn ? 'Welcome!' : 'Please log in' }}</p>
<img src="{{ imageUrl }}" alt="{{ imageAlt }}">
```

#### React (JSX)
```tsx
<h1>{title}</h1>
<p>{user.name}</p>
<p>{2 + 2}</p>
<p>{isLoggedIn ? 'Welcome!' : 'Please log in'}</p>
<img src={imageUrl} alt={imageAlt} />
```

**Comparison:** Angular uses double curly braces `{{ }}`, React uses single `{ }`. Both support expressions inside.

---

### Dynamic Attributes (Property Binding)

#### Angular
```html
<!-- Property binding with square brackets -->
<img [src]="imageUrl" [alt]="imageAlt">
<button [disabled]="isLoading">Submit</button>
<div [class.active]="isActive">Tab</div>
<div [style.color]="textColor">Styled text</div>
<input [value]="username">
```

#### React (JSX)
```tsx
<img src={imageUrl} alt={imageAlt} />
<button disabled={isLoading}>Submit</button>
<div className={isActive ? 'active' : ''}>Tab</div>
<div style={{ color: textColor }}>Styled text</div>
<input value={username} />
```

**Key:** Angular uses `[property]="expression"` syntax for dynamic binding. Without brackets, it's treated as a static string.

```html
<!-- STATIC string: literally "imageUrl" -->
<img src="imageUrl">

<!-- DYNAMIC binding: evaluates the variable imageUrl -->
<img [src]="imageUrl">
```

---

### Event Handling

#### Angular
```html
<!-- Event binding with parentheses -->
<button (click)="handleClick()">Click me</button>
<input (input)="onInput($event)">
<form (submit)="onSubmit($event)">
<div (mouseover)="onHover()">Hover me</div>
```

```typescript
// In the component class
export class MyComponent {
  handleClick(): void {
    console.log('Button clicked!');
  }

  onInput(event: Event): void {
    const target = event.target as HTMLInputElement;
    console.log(target.value);
  }

  onSubmit(event: Event): void {
    event.preventDefault();
    console.log('Form submitted!');
  }
}
```

#### React (JSX)
```tsx
<button onClick={handleClick}>Click me</button>
<input onInput={(e) => onInput(e)} />
<form onSubmit={(e) => onSubmit(e)}>
<div onMouseOver={onHover}>Hover me</div>
```

**Pattern:**
- Angular: `(eventName)="handler()"` — parentheses
- React: `onEventName={handler}` — camelCase prop

---

## 2.5 Template Reference Variables

Angular has a concept called **template reference variables** — a way to grab a reference to a DOM element directly in the template.

### Angular
```html
<!-- #myInput creates a reference to this input element -->
<input #myInput type="text" placeholder="Enter name">
<button (click)="greet(myInput.value)">Greet</button>
```

```typescript
export class GreetComponent {
  greet(name: string): void {
    alert(`Hello, ${name}!`);
  }
}
```

### React Equivalent (useRef)
```tsx
import { useRef } from 'react';

function GreetComponent() {
  const myInput = useRef<HTMLInputElement>(null);

  function greet() {
    alert(`Hello, ${myInput.current?.value}!`);
  }

  return (
    <>
      <input ref={myInput} type="text" placeholder="Enter name" />
      <button onClick={greet}>Greet</button>
    </>
  );
}
```

---

## 2.6 Component with Methods and Properties

### Angular — A Complete Example
```typescript
// counter.component.ts
import { Component } from '@angular/core';

@Component({
  selector: 'app-counter',
  standalone: true,
  template: `
    <div class="counter">
      <h2>Counter: {{ count }}</h2>
      <p>Status: {{ count > 0 ? 'Positive' : count === 0 ? 'Zero' : 'Negative' }}</p>
      <button (click)="increment()">+</button>
      <button (click)="decrement()">-</button>
      <button (click)="reset()">Reset</button>
    </div>
  `,
  styles: [`
    .counter { text-align: center; padding: 20px; }
    button {
      margin: 0 5px;
      padding: 8px 16px;
      font-size: 16px;
      cursor: pointer;
    }
  `]
})
export class CounterComponent {
  count: number = 0;

  increment(): void {
    this.count++;          // ← "this" is required in Angular classes
  }

  decrement(): void {
    this.count--;
  }

  reset(): void {
    this.count = 0;
  }
}
```

**Important:** In Angular, you mutate properties directly (`this.count++`). Angular's change detection automatically picks up the change and updates the DOM. No `setState` needed!

### React Equivalent
```tsx
// Counter.tsx
import { useState } from 'react';

function Counter() {
  const [count, setCount] = useState(0);

  return (
    <div className="counter">
      <h2>Counter: {count}</h2>
      <p>Status: {count > 0 ? 'Positive' : count === 0 ? 'Zero' : 'Negative'}</p>
      <button onClick={() => setCount(c => c + 1)}>+</button>
      <button onClick={() => setCount(c => c - 1)}>-</button>
      <button onClick={() => setCount(0)}>Reset</button>
    </div>
  );
}
```

**Key Difference:**
- React: `useState` + `setState` — immutable state updates
- Angular: Direct property mutation (`this.count++`) — Angular detects changes automatically

---

## 2.7 Inline vs External Templates

### Inline (good for small components)
```typescript
@Component({
  selector: 'app-badge',
  standalone: true,
  template: `<span class="badge">{{ label }}</span>`,
  styles: [`.badge { padding: 4px 8px; background: #007bff; color: white; border-radius: 4px; }`]
})
export class BadgeComponent {
  label: string = 'New';
}
```

### External (good for larger components)
```typescript
@Component({
  selector: 'app-dashboard',
  standalone: true,
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})
export class DashboardComponent {
  // ...
}
```

**Rule of thumb:** If your template is more than ~10 lines, use an external file.

---

## 2.8 Component Scoped Styles

Angular **automatically scopes CSS to the component** — no CSS modules or styled-components needed!

```typescript
// hero.component.ts
@Component({
  selector: 'app-hero',
  standalone: true,
  template: `<h1 class="title">Hero Section</h1>`,
  styles: [`
    /* This .title ONLY affects this component */
    .title {
      font-size: 48px;
      color: navy;
    }
  `]
})
export class HeroComponent {}
```

```typescript
// footer.component.ts
@Component({
  selector: 'app-footer',
  standalone: true,
  template: `<p class="title">Footer</p>`,
  styles: [`
    /* This .title ONLY affects this component — no conflict! */
    .title {
      font-size: 12px;
      color: gray;
    }
  `]
})
export class FooterComponent {}
```

### React Equivalent
```tsx
// In React, you'd need CSS Modules:
import styles from './Hero.module.css';

function Hero() {
  return <h1 className={styles.title}>Hero Section</h1>;
}
```

Angular does this **automatically** with a technique called View Encapsulation. It adds unique attributes to elements and rewrites CSS selectors to match.

---

## Summary

| Concept | Angular | React |
|---------|---------|-------|
| Component type | Class with @Component | Function |
| Template | Separate HTML or inline template | JSX in same file |
| Variable display | `{{ variable }}` | `{variable}` |
| Property binding | `[attr]="value"` | `attr={value}` |
| Event binding | `(event)="handler()"` | `onEvent={handler}` |
| State updates | Direct mutation: `this.x = 5` | `setState(5)` |
| Scoped styles | Built-in (automatic) | CSS Modules / styled-components |
| Using components | `imports: [Component]` in decorator | Just import and use in JSX |
| DOM reference | `#myRef` template variable | `useRef()` |

---

## Exercise

1. Create a `ProfileCard` component that displays: name, email, and a bio
2. Add a "Show More / Show Less" button that toggles the bio visibility
3. Use property binding to dynamically set an avatar image URL
4. Add a click counter that shows how many times the profile was viewed

**Next Chapter:** [Data Binding →](03-data-binding.md)
