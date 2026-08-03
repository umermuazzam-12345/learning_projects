# Chapter 04: Directives

Directives are Angular's way of adding behavior to the DOM. Think of them as special instructions that tell Angular to do something with a DOM element.

---

## 4.1 Types of Directives

```
Directives
├── Component Directives     → Components are directives with templates
├── Structural Directives    → Change the DOM layout (add/remove elements)
│   ├── @if / *ngIf
│   ├── @for / *ngFor
│   └── @switch / *ngSwitch
└── Attribute Directives     → Change appearance or behavior
    ├── ngClass
    ├── ngStyle
    └── Custom directives
```

> **Modern Angular (v17+)** introduced new **control flow syntax** (`@if`, `@for`, `@switch`) that replaces the older `*ngIf`, `*ngFor`, `*ngSwitch`. This course teaches the modern syntax but shows the old syntax for reference.

---

## 4.2 Conditional Rendering — `@if`

### Angular (Modern — v17+)
```typescript
import { Component } from '@angular/core';

@Component({
  selector: 'app-conditional',
  standalone: true,
  template: `
    <!-- Basic @if -->
    @if (isLoggedIn) {
      <p>Welcome back, {{ username }}!</p>
    }

    <!-- @if with @else -->
    @if (isLoggedIn) {
      <nav>Dashboard | Profile | Settings</nav>
    } @else {
      <nav>Login | Register</nav>
    }

    <!-- @if / @else if / @else -->
    @if (role === 'admin') {
      <p>Admin Panel</p>
    } @else if (role === 'editor') {
      <p>Editor Dashboard</p>
    } @else if (role === 'viewer') {
      <p>Viewer Mode</p>
    } @else {
      <p>Unknown Role</p>
    }

    <!-- With complex expressions -->
    @if (items.length > 0 && !isLoading) {
      <p>Showing {{ items.length }} items</p>
    } @else if (isLoading) {
      <p>Loading...</p>
    } @else {
      <p>No items found.</p>
    }

    <button (click)="toggleLogin()">Toggle Login</button>
  `
})
export class ConditionalComponent {
  isLoggedIn: boolean = false;
  username: string = 'John';
  role: string = 'editor';
  items: string[] = ['Item 1', 'Item 2'];
  isLoading: boolean = false;

  toggleLogin(): void {
    this.isLoggedIn = !this.isLoggedIn;
  }
}
```

### Angular (Legacy — pre v17)
```html
<!-- Old syntax using *ngIf — still works but not recommended -->
<p *ngIf="isLoggedIn">Welcome back!</p>

<p *ngIf="isLoggedIn; else loggedOutTpl">Welcome!</p>
<ng-template #loggedOutTpl>
  <p>Please log in.</p>
</ng-template>
```

### React Equivalent
```tsx
function Conditional() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const role = 'editor';
  const items = ['Item 1', 'Item 2'];

  return (
    <>
      {/* Basic conditional */}
      {isLoggedIn && <p>Welcome back, {username}!</p>}

      {/* Ternary */}
      {isLoggedIn ? (
        <nav>Dashboard | Profile | Settings</nav>
      ) : (
        <nav>Login | Register</nav>
      )}

      {/* Multiple conditions — nested ternaries (ugly!) or extract */}
      {role === 'admin' ? (
        <p>Admin Panel</p>
      ) : role === 'editor' ? (
        <p>Editor Dashboard</p>
      ) : role === 'viewer' ? (
        <p>Viewer Mode</p>
      ) : (
        <p>Unknown Role</p>
      )}

      <button onClick={() => setIsLoggedIn(!isLoggedIn)}>Toggle</button>
    </>
  );
}
```

**Angular Advantage:** The `@if / @else if / @else` syntax is much cleaner than React's nested ternaries!

---

## 4.3 Looping — `@for`

### Angular (Modern)
```typescript
@Component({
  selector: 'app-lists',
  standalone: true,
  template: `
    <!-- Basic loop -->
    <ul>
      @for (user of users; track user.id) {
        <li>{{ user.name }} - {{ user.email }}</li>
      }
    </ul>

    <!-- With index -->
    <ul>
      @for (item of items; track item; let i = $index) {
        <li>{{ i + 1 }}. {{ item }}</li>
      }
    </ul>

    <!-- Available implicit variables -->
    <ul>
      @for (item of items; track item;
            let i = $index;
            let first = $first;
            let last = $last;
            let even = $even;
            let odd = $odd;
            let count = $count) {
        <li [class.first]="first"
            [class.last]="last"
            [class.even]="even"
            [class.odd]="odd">
          {{ i + 1 }}/{{ count }}: {{ item }}
        </li>
      }
    </ul>

    <!-- Empty state with @empty -->
    @for (item of filteredItems; track item.id) {
      <div class="card">{{ item.name }}</div>
    } @empty {
      <p>No items found. Try a different search.</p>
    }

    <!-- Nested loops -->
    @for (category of categories; track category.name) {
      <h3>{{ category.name }}</h3>
      <ul>
        @for (product of category.products; track product.id) {
          <li>{{ product.name }} - \${{ product.price }}</li>
        }
      </ul>
    }
  `
})
export class ListsComponent {
  users = [
    { id: 1, name: 'Alice', email: 'alice@test.com' },
    { id: 2, name: 'Bob', email: 'bob@test.com' },
    { id: 3, name: 'Charlie', email: 'charlie@test.com' },
  ];

  items = ['Apple', 'Banana', 'Cherry'];
  filteredItems: any[] = [];

  categories = [
    {
      name: 'Electronics',
      products: [
        { id: 1, name: 'Laptop', price: 999 },
        { id: 2, name: 'Phone', price: 699 },
      ]
    },
    {
      name: 'Books',
      products: [
        { id: 3, name: 'TypeScript Handbook', price: 39 },
        { id: 4, name: 'Angular Guide', price: 49 },
      ]
    }
  ];
}
```

### The `track` Expression

`track` is **required** in `@for`. It tells Angular how to identify each item for efficient DOM updates — exactly like React's `key` prop.

```html
<!-- Track by object property (most common) -->
@for (user of users; track user.id) { ... }

<!-- Track by the item itself (for primitives) -->
@for (item of items; track item) { ... }

<!-- Track by index (use sparingly — same as React index key) -->
@for (item of items; track $index) { ... }
```

### React Equivalent
```tsx
function Lists() {
  const users = [
    { id: 1, name: 'Alice', email: 'alice@test.com' },
    { id: 2, name: 'Bob', email: 'bob@test.com' },
  ];

  return (
    <>
      {/* Basic loop */}
      <ul>
        {users.map(user => (
          <li key={user.id}>{user.name} - {user.email}</li>
        ))}
      </ul>

      {/* With index */}
      <ul>
        {items.map((item, i) => (
          <li key={item}>{i + 1}. {item}</li>
        ))}
      </ul>

      {/* Empty state — manual check */}
      {filteredItems.length > 0 ? (
        filteredItems.map(item => <div key={item.id}>{item.name}</div>)
      ) : (
        <p>No items found.</p>
      )}
    </>
  );
}
```

**Angular Advantage:** `@empty` block is much cleaner than React's ternary for empty lists!

---

## 4.4 Switch Statements — `@switch`

### Angular
```typescript
@Component({
  selector: 'app-status',
  standalone: true,
  template: `
    @switch (orderStatus) {
      @case ('pending') {
        <div class="badge yellow">⏳ Pending</div>
      }
      @case ('processing') {
        <div class="badge blue">🔄 Processing</div>
      }
      @case ('shipped') {
        <div class="badge purple">📦 Shipped</div>
      }
      @case ('delivered') {
        <div class="badge green">✅ Delivered</div>
      }
      @default {
        <div class="badge gray">❓ Unknown</div>
      }
    }

    <select [(ngModel)]="orderStatus">
      <option value="pending">Pending</option>
      <option value="processing">Processing</option>
      <option value="shipped">Shipped</option>
      <option value="delivered">Delivered</option>
    </select>
  `
})
export class StatusComponent {
  orderStatus: string = 'pending';
}
```

### React Equivalent
```tsx
// React has no built-in switch for JSX — you use functions or objects
function Status() {
  const [orderStatus, setOrderStatus] = useState('pending');

  const renderStatus = () => {
    switch (orderStatus) {
      case 'pending': return <div className="badge yellow">⏳ Pending</div>;
      case 'processing': return <div className="badge blue">🔄 Processing</div>;
      case 'shipped': return <div className="badge purple">📦 Shipped</div>;
      case 'delivered': return <div className="badge green">✅ Delivered</div>;
      default: return <div className="badge gray">❓ Unknown</div>;
    }
  };

  return (
    <>
      {renderStatus()}
      <select value={orderStatus} onChange={e => setOrderStatus(e.target.value)}>
        <option value="pending">Pending</option>
        {/* ... */}
      </select>
    </>
  );
}
```

---

## 4.5 Attribute Directives — `ngClass` and `ngStyle`

We covered these briefly in Chapter 3, but let's go deeper.

### ngClass
```typescript
import { Component } from '@angular/core';
import { NgClass } from '@angular/common';

@Component({
  selector: 'app-styling',
  standalone: true,
  imports: [NgClass],
  template: `
    <!-- Object syntax -->
    <div [ngClass]="{
      'active': isActive,
      'disabled': isDisabled,
      'highlighted': isHighlighted
    }">
      Multiple conditional classes
    </div>

    <!-- String syntax -->
    <div [ngClass]="'card ' + theme + ' ' + size">
      String classes
    </div>

    <!-- Array syntax -->
    <div [ngClass]="['card', theme, isActive ? 'active' : '']">
      Array classes
    </div>
  `
})
export class StylingComponent {
  isActive = true;
  isDisabled = false;
  isHighlighted = true;
  theme = 'dark';
  size = 'large';
}
```

---

## 4.6 Custom Attribute Directive

You can create custom directives that add behavior to elements — like custom hooks for the DOM.

### Angular — Highlight Directive
```typescript
// highlight.directive.ts
import { Directive, ElementRef, HostListener, Input } from '@angular/core';

@Directive({
  selector: '[appHighlight]',    // Attribute selector — used as an attribute
  standalone: true
})
export class HighlightDirective {
  @Input() appHighlight: string = 'yellow';  // The highlight color
  @Input() defaultColor: string = '';

  constructor(private el: ElementRef) {}

  @HostListener('mouseenter') onMouseEnter(): void {
    this.highlight(this.appHighlight || 'yellow');
  }

  @HostListener('mouseleave') onMouseLeave(): void {
    this.highlight(this.defaultColor);
  }

  private highlight(color: string): void {
    this.el.nativeElement.style.backgroundColor = color;
  }
}
```

### Using the Custom Directive
```typescript
import { Component } from '@angular/core';
import { HighlightDirective } from './highlight.directive';

@Component({
  selector: 'app-demo',
  standalone: true,
  imports: [HighlightDirective],
  template: `
    <p appHighlight="lightblue">Hover me — I turn light blue!</p>
    <p appHighlight="pink" defaultColor="lightyellow">
      I start yellow, hover to turn pink
    </p>
    <p appHighlight>Default yellow highlight</p>
  `
})
export class DemoComponent {}
```

### React Equivalent — Custom Hook
```tsx
// React doesn't have directives — you use hooks or HOCs
function useHighlight(hoverColor: string = 'yellow', defaultColor: string = '') {
  const [bg, setBg] = useState(defaultColor);

  return {
    style: { backgroundColor: bg },
    onMouseEnter: () => setBg(hoverColor),
    onMouseLeave: () => setBg(defaultColor),
  };
}

// Usage
function Demo() {
  const highlight = useHighlight('lightblue');
  return <p {...highlight}>Hover me!</p>;
}
```

**Comparison:**
- Angular directive: Reusable behavior attached to ANY element via an HTML attribute
- React hook: Returns props that you spread onto an element

---

## 4.7 Structural Directive Example — Custom `appRepeat`

```typescript
// repeat.directive.ts
import { Directive, Input, TemplateRef, ViewContainerRef } from '@angular/core';

@Directive({
  selector: '[appRepeat]',
  standalone: true
})
export class RepeatDirective {
  @Input() set appRepeat(times: number) {
    this.viewContainer.clear();
    for (let i = 0; i < times; i++) {
      this.viewContainer.createEmbeddedView(this.templateRef);
    }
  }

  constructor(
    private templateRef: TemplateRef<any>,
    private viewContainer: ViewContainerRef
  ) {}
}

// Usage:
// <p *appRepeat="3">This paragraph repeats 3 times!</p>
```

---

## 4.8 Practical Example — Todo List

### Angular
```typescript
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';

interface Todo {
  id: number;
  text: string;
  completed: boolean;
}

@Component({
  selector: 'app-todo',
  standalone: true,
  imports: [FormsModule],
  template: `
    <div class="todo-app">
      <h1>Todo List</h1>

      <div class="input-group">
        <input [(ngModel)]="newTodo"
               placeholder="Add a todo..."
               (keyup.enter)="addTodo()">
        <button (click)="addTodo()" [disabled]="!newTodo.trim()">Add</button>
      </div>

      <div class="filters">
        <button (click)="filter = 'all'" [class.active]="filter === 'all'">
          All ({{ todos.length }})
        </button>
        <button (click)="filter = 'active'" [class.active]="filter === 'active'">
          Active ({{ activeTodos.length }})
        </button>
        <button (click)="filter = 'completed'" [class.active]="filter === 'completed'">
          Completed ({{ completedTodos.length }})
        </button>
      </div>

      @for (todo of filteredTodos; track todo.id) {
        <div class="todo-item" [class.completed]="todo.completed">
          <input type="checkbox" [(ngModel)]="todo.completed">
          <span>{{ todo.text }}</span>
          <button (click)="removeTodo(todo.id)">×</button>
        </div>
      } @empty {
        <p class="empty">No todos yet. Add one above!</p>
      }

      @if (completedTodos.length > 0) {
        <button (click)="clearCompleted()" class="clear-btn">
          Clear completed ({{ completedTodos.length }})
        </button>
      }
    </div>
  `,
  styles: [`
    .todo-app { max-width: 500px; margin: 0 auto; padding: 20px; }
    .input-group { display: flex; gap: 8px; margin-bottom: 16px; }
    .input-group input { flex: 1; padding: 8px; }
    .filters { display: flex; gap: 8px; margin-bottom: 16px; }
    .filters button.active { font-weight: bold; background: #007bff; color: white; }
    .todo-item { display: flex; align-items: center; gap: 8px; padding: 8px; }
    .todo-item.completed span { text-decoration: line-through; opacity: 0.5; }
    .empty { color: #999; text-align: center; }
  `]
})
export class TodoComponent {
  newTodo: string = '';
  filter: 'all' | 'active' | 'completed' = 'all';
  nextId: number = 1;

  todos: Todo[] = [];

  get activeTodos(): Todo[] {
    return this.todos.filter(t => !t.completed);
  }

  get completedTodos(): Todo[] {
    return this.todos.filter(t => t.completed);
  }

  get filteredTodos(): Todo[] {
    switch (this.filter) {
      case 'active': return this.activeTodos;
      case 'completed': return this.completedTodos;
      default: return this.todos;
    }
  }

  addTodo(): void {
    if (!this.newTodo.trim()) return;
    this.todos.push({
      id: this.nextId++,
      text: this.newTodo.trim(),
      completed: false
    });
    this.newTodo = '';
  }

  removeTodo(id: number): void {
    this.todos = this.todos.filter(t => t.id !== id);
  }

  clearCompleted(): void {
    this.todos = this.activeTodos;
  }
}
```

### React Equivalent
```tsx
import { useState, useMemo } from 'react';

interface Todo {
  id: number;
  text: string;
  completed: boolean;
}

function TodoApp() {
  const [newTodo, setNewTodo] = useState('');
  const [filter, setFilter] = useState<'all' | 'active' | 'completed'>('all');
  const [todos, setTodos] = useState<Todo[]>([]);
  const [nextId, setNextId] = useState(1);

  const activeTodos = useMemo(() => todos.filter(t => !t.completed), [todos]);
  const completedTodos = useMemo(() => todos.filter(t => t.completed), [todos]);
  const filteredTodos = useMemo(() => {
    switch (filter) {
      case 'active': return activeTodos;
      case 'completed': return completedTodos;
      default: return todos;
    }
  }, [filter, todos]);

  const addTodo = () => {
    if (!newTodo.trim()) return;
    setTodos([...todos, { id: nextId, text: newTodo.trim(), completed: false }]);
    setNextId(nextId + 1);
    setNewTodo('');
  };

  const toggleTodo = (id: number) => {
    setTodos(todos.map(t => t.id === id ? { ...t, completed: !t.completed } : t));
  };

  const removeTodo = (id: number) => {
    setTodos(todos.filter(t => t.id !== id));
  };

  return (
    <div className="todo-app">
      <h1>Todo List</h1>
      <div className="input-group">
        <input
          value={newTodo}
          onChange={e => setNewTodo(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && addTodo()}
          placeholder="Add a todo..."
        />
        <button onClick={addTodo} disabled={!newTodo.trim()}>Add</button>
      </div>
      {filteredTodos.length > 0 ? (
        filteredTodos.map(todo => (
          <div key={todo.id} className={`todo-item ${todo.completed ? 'completed' : ''}`}>
            <input type="checkbox" checked={todo.completed} onChange={() => toggleTodo(todo.id)} />
            <span>{todo.text}</span>
            <button onClick={() => removeTodo(todo.id)}>×</button>
          </div>
        ))
      ) : (
        <p className="empty">No todos yet.</p>
      )}
    </div>
  );
}
```

**Notice:** Angular mutates directly (`this.todos.push(...)`, `todo.completed = !todo.completed`) while React requires immutable updates (`setTodos([...todos, newItem])`, `todos.map(...)`).

---

## Summary

| Concept | Angular | React |
|---------|---------|-------|
| Conditional | `@if (cond) { } @else { }` | `{cond ? <A/> : <B/>}` |
| Loops | `@for (item of items; track item.id) { }` | `{items.map(item => ...)}` |
| Empty state | `@empty { }` | Manual `items.length === 0` check |
| Switch | `@switch (val) { @case ('x') { } }` | `switch` in a function |
| Dynamic classes | `[ngClass]`, `[class.name]="bool"` | `className={...}` |
| Dynamic styles | `[ngStyle]`, `[style.prop]="val"` | `style={{...}}` |
| Custom behavior | Custom directives | Custom hooks |
| Track/Key | `track item.id` | `key={item.id}` |

---

## Exercise

1. Build a filterable product list with `@for`, `@if`, and `@empty`
2. Create a traffic light component using `@switch`
3. Create a custom directive `appTooltip` that shows a tooltip on hover

**Next Chapter:** [Pipes →](05-pipes.md)
