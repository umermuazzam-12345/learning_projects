# Chapter 14: State Management

Angular offers multiple approaches to state management — from simple services to Signals to full-blown NgRx (Angular's Redux).

---

## 14.1 State Management Spectrum

```
Simple ◄──────────────────────────────────────► Complex
  │                                                │
  Component State     Service State     Signals     NgRx
  (this.count)        (BehaviorSubject)  (signal()) (Store/Actions/Reducers)
  │                   │                  │          │
  React equivalent:   React equivalent:  React:     React:
  useState            Context/Zustand    useSignal  Redux
```

---

## 14.2 Component State — Direct Properties

The simplest approach: just use class properties.

```typescript
@Component({
  selector: 'app-counter',
  standalone: true,
  template: `
    <p>Count: {{ count }}</p>
    <button (click)="count++">+1</button>
  `
})
export class CounterComponent {
  count = 0;   // Angular detects changes automatically
}
```

**React:** `const [count, setCount] = useState(0)`

---

## 14.3 Service-Based State (BehaviorSubject)

We covered this in Chapter 09. This is the most common approach for medium apps.

```typescript
// store/app-state.service.ts
@Injectable({ providedIn: 'root' })
export class AppStateService {
  // State
  private userSubject = new BehaviorSubject<User | null>(null);
  private cartSubject = new BehaviorSubject<CartItem[]>([]);
  private themeSubject = new BehaviorSubject<'light' | 'dark'>('light');

  // Selectors (read-only observables)
  user$ = this.userSubject.asObservable();
  cart$ = this.cartSubject.asObservable();
  theme$ = this.themeSubject.asObservable();

  cartTotal$ = this.cart$.pipe(
    map(items => items.reduce((sum, i) => sum + i.price * i.quantity, 0))
  );

  cartCount$ = this.cart$.pipe(
    map(items => items.reduce((sum, i) => sum + i.quantity, 0))
  );

  // Actions
  setUser(user: User | null): void {
    this.userSubject.next(user);
  }

  addToCart(item: CartItem): void {
    const current = this.cartSubject.getValue();
    const existing = current.find(i => i.id === item.id);
    if (existing) {
      existing.quantity++;
      this.cartSubject.next([...current]);
    } else {
      this.cartSubject.next([...current, { ...item, quantity: 1 }]);
    }
  }

  toggleTheme(): void {
    const current = this.themeSubject.getValue();
    this.themeSubject.next(current === 'light' ? 'dark' : 'light');
  }
}
```

---

## 14.4 Angular Signals (Angular 16+) — The Future

**Signals** are Angular's newest reactivity primitive. They're simpler than RxJS for component state and offer better performance. Think of them as Angular's `useState` + automatic `useMemo`.

### Basic Signals

```typescript
import { Component, signal, computed, effect } from '@angular/core';

@Component({
  selector: 'app-counter',
  standalone: true,
  template: `
    <h2>Count: {{ count() }}</h2>            <!-- Call signal as function -->
    <p>Double: {{ doubleCount() }}</p>       <!-- Computed signal -->
    <p>{{ message() }}</p>

    <button (click)="increment()">+1</button>
    <button (click)="decrement()">-1</button>
    <button (click)="reset()">Reset</button>
  `
})
export class CounterComponent {
  // signal() = useState()
  count = signal(0);

  // computed() = useMemo()
  doubleCount = computed(() => this.count() * 2);

  message = computed(() => {
    const c = this.count();
    if (c > 10) return 'Wow, high count!';
    if (c < 0) return 'Gone negative!';
    return `Count is ${c}`;
  });

  // effect() = useEffect() — runs when dependencies change
  constructor() {
    effect(() => {
      console.log('Count changed to:', this.count());
      // Auto-tracks dependencies — no dependency array needed!
    });
  }

  increment(): void {
    this.count.update(c => c + 1);    // Like setCount(c => c + 1)
  }

  decrement(): void {
    this.count.update(c => c - 1);
  }

  reset(): void {
    this.count.set(0);                 // Like setCount(0)
  }
}
```

### React Comparison

| Angular Signal | React Hook | Description |
|---------------|-----------|-------------|
| `signal(0)` | `useState(0)` | Reactive value |
| `count()` | `count` | Read value (signals need `()`) |
| `count.set(5)` | `setCount(5)` | Set new value |
| `count.update(c => c + 1)` | `setCount(c => c + 1)` | Update based on previous |
| `computed(() => ...)` | `useMemo(() => ..., [deps])` | Derived value |
| `effect(() => ...)` | `useEffect(() => ..., [deps])` | Side effects |

**Key Difference:** Angular signals auto-track dependencies — no dependency array needed! Angular knows what signals you read inside `computed()` and `effect()`.

---

### Signals in a Service

```typescript
// todo-store.service.ts
import { Injectable, signal, computed } from '@angular/core';

interface Todo {
  id: number;
  title: string;
  completed: boolean;
}

@Injectable({ providedIn: 'root' })
export class TodoStore {
  // State as signals
  private todos = signal<Todo[]>([]);
  private filter = signal<'all' | 'active' | 'completed'>('all');

  // Computed values (auto-derived)
  filteredTodos = computed(() => {
    const todos = this.todos();
    const filter = this.filter();
    switch (filter) {
      case 'active': return todos.filter(t => !t.completed);
      case 'completed': return todos.filter(t => t.completed);
      default: return todos;
    }
  });

  activeCount = computed(() =>
    this.todos().filter(t => !t.completed).length
  );

  completedCount = computed(() =>
    this.todos().filter(t => t.completed).length
  );

  // Actions
  addTodo(title: string): void {
    this.todos.update(todos => [
      ...todos,
      { id: Date.now(), title, completed: false }
    ]);
  }

  toggleTodo(id: number): void {
    this.todos.update(todos =>
      todos.map(t => t.id === id ? { ...t, completed: !t.completed } : t)
    );
  }

  removeTodo(id: number): void {
    this.todos.update(todos => todos.filter(t => t.id !== id));
  }

  setFilter(filter: 'all' | 'active' | 'completed'): void {
    this.filter.set(filter);
  }

  clearCompleted(): void {
    this.todos.update(todos => todos.filter(t => !t.completed));
  }
}
```

### Using in Component
```typescript
@Component({
  selector: 'app-todo-page',
  standalone: true,
  imports: [FormsModule],
  template: `
    <h1>Todos</h1>
    <input [(ngModel)]="newTitle" (keyup.enter)="add()" placeholder="New todo...">

    <div class="filters">
      <button (click)="store.setFilter('all')">All</button>
      <button (click)="store.setFilter('active')">Active ({{ store.activeCount() }})</button>
      <button (click)="store.setFilter('completed')">Done ({{ store.completedCount() }})</button>
    </div>

    @for (todo of store.filteredTodos(); track todo.id) {
      <div [class.completed]="todo.completed">
        <input type="checkbox" [checked]="todo.completed"
               (change)="store.toggleTodo(todo.id)">
        <span>{{ todo.title }}</span>
        <button (click)="store.removeTodo(todo.id)">×</button>
      </div>
    } @empty {
      <p>No todos</p>
    }
  `
})
export class TodoPageComponent {
  store = inject(TodoStore);
  newTitle = '';

  add(): void {
    if (this.newTitle.trim()) {
      this.store.addTodo(this.newTitle.trim());
      this.newTitle = '';
    }
  }
}
```

---

## 14.5 NgRx — Angular's Redux (For Large Apps)

NgRx follows the same Redux pattern you may know from React.

```bash
npm install @ngrx/store @ngrx/effects @ngrx/store-devtools
```

### Quick Overview
```
┌──────────────────────────────────────────┐
│                 NgRx Flow                │
│                                          │
│  Component ──dispatch──▶ Action          │
│                            │             │
│                            ▼             │
│                         Reducer          │
│                            │             │
│                            ▼             │
│                          Store           │
│                            │             │
│  Component ◀──select───────┘             │
│                                          │
│  Side Effects: Action ──▶ Effect ──▶ Action │
└──────────────────────────────────────────┘
```

### NgRx — Counter Example
```typescript
// counter.actions.ts
import { createAction, props } from '@ngrx/store';

export const increment = createAction('[Counter] Increment');
export const decrement = createAction('[Counter] Decrement');
export const reset = createAction('[Counter] Reset');
export const set = createAction('[Counter] Set', props<{ value: number }>());
```

```typescript
// counter.reducer.ts
import { createReducer, on } from '@ngrx/store';
import { increment, decrement, reset, set } from './counter.actions';

export const initialState = 0;

export const counterReducer = createReducer(
  initialState,
  on(increment, (state) => state + 1),
  on(decrement, (state) => state - 1),
  on(reset, () => 0),
  on(set, (_, { value }) => value)
);
```

```typescript
// app.config.ts
import { provideStore } from '@ngrx/store';
import { counterReducer } from './store/counter.reducer';

export const appConfig: ApplicationConfig = {
  providers: [
    provideStore({ count: counterReducer })
  ]
};
```

```typescript
// counter.component.ts
import { Component, inject } from '@angular/core';
import { Store } from '@ngrx/store';
import { AsyncPipe } from '@angular/common';
import { increment, decrement, reset } from '../store/counter.actions';

@Component({
  selector: 'app-counter',
  standalone: true,
  imports: [AsyncPipe],
  template: `
    <h2>Count: {{ count$ | async }}</h2>
    <button (click)="onIncrement()">+1</button>
    <button (click)="onDecrement()">-1</button>
    <button (click)="onReset()">Reset</button>
  `
})
export class CounterComponent {
  private store = inject(Store);
  count$ = this.store.select('count');

  onIncrement() { this.store.dispatch(increment()); }
  onDecrement() { this.store.dispatch(decrement()); }
  onReset() { this.store.dispatch(reset()); }
}
```

### React Redux Comparison

| NgRx | Redux Toolkit |
|------|--------------|
| `createAction()` | `createAction()` |
| `createReducer()` | `createSlice()` |
| `provideStore()` | `<Provider store={store}>` |
| `store.select()` | `useSelector()` |
| `store.dispatch()` | `useDispatch()` |
| `createEffect()` | `createAsyncThunk()` |

---

## 14.6 When to Use What

| Approach | When to Use | Complexity |
|----------|------------|------------|
| Component properties | Local UI state only | Simple |
| Signals | Shared state in small-medium apps | Low-Medium |
| Service + BehaviorSubject | Shared state, reactive streams | Medium |
| NgRx | Large apps, complex state, teams | High |

**Recommendation for most apps:** Start with **Signals in services**. Graduate to NgRx only when you need time-travel debugging, strict action logging, or complex async workflows.

---

## Exercise

1. Build a shopping cart with Signals — products page, cart page, cart badge in header
2. Refactor the todo app to use a signal-based store service
3. (Advanced) Implement the same counter with NgRx

**Next Chapter:** [Modules & Lazy Loading →](15-modules-and-lazy-loading.md)
