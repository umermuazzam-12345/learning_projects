# Chapter 06: Component Communication

Just like React, Angular components need to talk to each other. Here's how Angular handles the data flow between parent and child components.

---

## 6.1 The Big Picture

```
┌─────────────────────────────────────────────┐
│              PARENT COMPONENT               │
│                                             │
│  ┌──── @Input() ────▶ CHILD ──────┐       │
│  │    (props)          COMPONENT   │       │
│  │                                 │       │
│  └──── @Output() ◀── EventEmitter─┘       │
│        (callback props)                     │
│                                             │
│  ViewChild — Parent accesses child directly │
│  Content Projection — Angular's "children"  │
│  Services — Shared state (like Context)     │
└─────────────────────────────────────────────┘
```

---

## 6.2 @Input() — Parent to Child (Props)

### Angular
```typescript
// child: user-card.component.ts
import { Component, Input } from '@angular/core';

@Component({
  selector: 'app-user-card',
  standalone: true,
  template: `
    <div class="card">
      <h3>{{ name }}</h3>
      <p>{{ email }}</p>
      <p>Role: {{ role }}</p>
      @if (isActive) {
        <span class="badge active">Active</span>
      } @else {
        <span class="badge inactive">Inactive</span>
      }
    </div>
  `
})
export class UserCardComponent {
  @Input() name: string = '';           // Required-ish (empty default)
  @Input() email: string = '';
  @Input() role: string = 'viewer';     // Default value
  @Input() isActive: boolean = true;    // Default value
}
```

```typescript
// parent: app.component.ts
import { Component } from '@angular/core';
import { UserCardComponent } from './components/user-card/user-card.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [UserCardComponent],
  template: `
    <!-- Pass data to child via property binding -->
    <app-user-card
      [name]="'Alice Johnson'"
      [email]="'alice@example.com'"
      [role]="'admin'"
      [isActive]="true"
    />

    <!-- Using component data -->
    <app-user-card
      [name]="currentUser.name"
      [email]="currentUser.email"
      [role]="currentUser.role"
      [isActive]="currentUser.isActive"
    />

    <!-- Static strings don't need brackets -->
    <app-user-card
      name="Bob Smith"
      email="bob@example.com"
      role="editor"
      [isActive]="false"
    />
  `
})
export class AppComponent {
  currentUser = {
    name: 'Charlie Brown',
    email: 'charlie@example.com',
    role: 'editor',
    isActive: true
  };
}
```

### React Equivalent
```tsx
// Child
interface UserCardProps {
  name: string;
  email: string;
  role?: string;
  isActive?: boolean;
}

function UserCard({ name, email, role = 'viewer', isActive = true }: UserCardProps) {
  return (
    <div className="card">
      <h3>{name}</h3>
      <p>{email}</p>
      <p>Role: {role}</p>
      <span className={`badge ${isActive ? 'active' : 'inactive'}`}>
        {isActive ? 'Active' : 'Inactive'}
      </span>
    </div>
  );
}

// Parent
function App() {
  return (
    <UserCard name="Alice Johnson" email="alice@example.com" role="admin" isActive={true} />
  );
}
```

### Required Inputs (Angular 16+)

```typescript
export class UserCardComponent {
  @Input({ required: true }) name!: string;   // Must be provided!
  @Input({ required: true }) email!: string;
  @Input() role: string = 'viewer';            // Optional with default
}
```

### Input Transform (Angular 16+)

```typescript
import { Component, Input, booleanAttribute, numberAttribute } from '@angular/core';

export class ProductComponent {
  // Automatically converts string "true"/"false" to boolean
  @Input({ transform: booleanAttribute }) featured: boolean = false;

  // Automatically converts string to number
  @Input({ transform: numberAttribute }) price: number = 0;
}

// Usage — these string attributes get auto-converted:
// <app-product featured price="29.99" />
```

---

## 6.3 @Output() — Child to Parent (Event Emitter)

This is Angular's version of React's callback props.

### Angular
```typescript
// child: search-bar.component.ts
import { Component, Output, EventEmitter } from '@angular/core';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-search-bar',
  standalone: true,
  imports: [FormsModule],
  template: `
    <div class="search-bar">
      <input [(ngModel)]="query"
             placeholder="Search..."
             (keyup.enter)="onSearch()">
      <button (click)="onSearch()">Search</button>
      <button (click)="onClear()">Clear</button>
    </div>
  `
})
export class SearchBarComponent {
  query: string = '';

  @Output() search = new EventEmitter<string>();     // Emits a string
  @Output() clear = new EventEmitter<void>();         // Emits nothing

  onSearch(): void {
    if (this.query.trim()) {
      this.search.emit(this.query);    // Send data UP to parent
    }
  }

  onClear(): void {
    this.query = '';
    this.clear.emit();                  // Notify parent
  }
}
```

```typescript
// parent: app.component.ts
import { Component } from '@angular/core';
import { SearchBarComponent } from './components/search-bar/search-bar.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [SearchBarComponent],
  template: `
    <h1>Product Search</h1>

    <!-- Listen to child events with parentheses -->
    <app-search-bar
      (search)="handleSearch($event)"
      (clear)="handleClear()"
    />

    <p>Last search: {{ lastSearch }}</p>
    <p>Results: {{ results.length }}</p>
  `
})
export class AppComponent {
  lastSearch: string = '';
  results: string[] = [];

  handleSearch(query: string): void {
    this.lastSearch = query;
    // Simulate search
    this.results = ['Result 1', 'Result 2', 'Result 3'];
    console.log('Searching for:', query);
  }

  handleClear(): void {
    this.lastSearch = '';
    this.results = [];
  }
}
```

### React Equivalent
```tsx
// Child
interface SearchBarProps {
  onSearch: (query: string) => void;
  onClear: () => void;
}

function SearchBar({ onSearch, onClear }: SearchBarProps) {
  const [query, setQuery] = useState('');

  return (
    <div className="search-bar">
      <input
        value={query}
        onChange={e => setQuery(e.target.value)}
        onKeyDown={e => e.key === 'Enter' && query.trim() && onSearch(query)}
      />
      <button onClick={() => onSearch(query)}>Search</button>
      <button onClick={() => { setQuery(''); onClear(); }}>Clear</button>
    </div>
  );
}

// Parent
function App() {
  const [lastSearch, setLastSearch] = useState('');

  return (
    <>
      <SearchBar
        onSearch={(q) => setLastSearch(q)}
        onClear={() => setLastSearch('')}
      />
      <p>Last search: {lastSearch}</p>
    </>
  );
}
```

**Comparison:**
- Angular: `@Output() search = new EventEmitter()` → `this.search.emit(data)` → `(search)="handler($event)"`
- React: Pass callback function as prop → Call `onSearch(data)` → `onSearch={(q) => ...}`

---

## 6.4 @Input + @Output = Two-Way Binding on Custom Components

```typescript
// child: rating.component.ts
import { Component, Input, Output, EventEmitter } from '@angular/core';

@Component({
  selector: 'app-rating',
  standalone: true,
  template: `
    @for (star of stars; track star) {
      <span
        (click)="setRating(star)"
        [class.filled]="star <= rating"
        class="star">
        ★
      </span>
    }
  `,
  styles: [`.star { cursor: pointer; font-size: 24px; color: #ccc; }
            .filled { color: gold; }`]
})
export class RatingComponent {
  @Input() rating: number = 0;
  @Output() ratingChange = new EventEmitter<number>();  // name + "Change" = two-way binding!

  stars = [1, 2, 3, 4, 5];

  setRating(value: number): void {
    this.rating = value;
    this.ratingChange.emit(value);
  }
}
```

```html
<!-- Parent — two-way binding works because Output is named "ratingChange" -->
<app-rating [(rating)]="movieRating" />
<p>You rated: {{ movieRating }} stars</p>

<!-- Which is shorthand for: -->
<app-rating [rating]="movieRating" (ratingChange)="movieRating = $event" />
```

**The Rule:** For two-way binding `[(x)]` to work, you need:
- `@Input() x`
- `@Output() xChange = new EventEmitter()`

---

## 6.5 ViewChild — Accessing Child Component Directly

### Angular
```typescript
// child: countdown.component.ts
import { Component } from '@angular/core';

@Component({
  selector: 'app-countdown',
  standalone: true,
  template: `<p>Time: {{ seconds }}s</p>`
})
export class CountdownComponent {
  seconds: number = 60;
  private intervalId: any;

  start(): void {
    this.intervalId = setInterval(() => {
      if (this.seconds > 0) this.seconds--;
    }, 1000);
  }

  stop(): void {
    clearInterval(this.intervalId);
  }

  reset(): void {
    this.stop();
    this.seconds = 60;
  }
}
```

```typescript
// parent
import { Component, ViewChild } from '@angular/core';
import { CountdownComponent } from './countdown/countdown.component';

@Component({
  selector: 'app-parent',
  standalone: true,
  imports: [CountdownComponent],
  template: `
    <app-countdown />

    <!-- Parent controls child directly -->
    <button (click)="timer.start()">Start</button>
    <button (click)="timer.stop()">Stop</button>
    <button (click)="timer.reset()">Reset</button>
  `
})
export class ParentComponent {
  @ViewChild(CountdownComponent) timer!: CountdownComponent;

  // You can also call child methods programmatically:
  // this.timer.start();
  // this.timer.seconds = 30;
}
```

### React Equivalent (useRef + useImperativeHandle)
```tsx
// Child
const Countdown = forwardRef((props, ref) => {
  const [seconds, setSeconds] = useState(60);

  useImperativeHandle(ref, () => ({
    start() { /* ... */ },
    stop() { /* ... */ },
    reset() { setSeconds(60); }
  }));

  return <p>Time: {seconds}s</p>;
});

// Parent
function Parent() {
  const timerRef = useRef(null);
  return (
    <>
      <Countdown ref={timerRef} />
      <button onClick={() => timerRef.current.start()}>Start</button>
    </>
  );
}
```

---

## 6.6 Content Projection — Angular's "children"

Content projection is how Angular passes template content into a child component — like React's `props.children`.

### Angular — Basic Projection
```typescript
// child: card.component.ts
@Component({
  selector: 'app-card',
  standalone: true,
  template: `
    <div class="card">
      <ng-content />   <!-- Projected content appears here -->
    </div>
  `,
  styles: [`.card { border: 1px solid #ddd; border-radius: 8px; padding: 16px; }`]
})
export class CardComponent {}
```

```html
<!-- Parent usage -->
<app-card>
  <h2>Card Title</h2>
  <p>This content is projected into the card!</p>
  <button>Action</button>
</app-card>
```

### React Equivalent
```tsx
function Card({ children }: { children: React.ReactNode }) {
  return <div className="card">{children}</div>;
}

// Usage
<Card>
  <h2>Card Title</h2>
  <p>This content is projected into the card!</p>
  <button>Action</button>
</Card>
```

### Multi-Slot Projection (Named Slots)

```typescript
// child: layout.component.ts
@Component({
  selector: 'app-layout',
  standalone: true,
  template: `
    <header>
      <ng-content select="[header]" />
    </header>
    <main>
      <ng-content />   <!-- Default slot (content without a selector) -->
    </main>
    <footer>
      <ng-content select="[footer]" />
    </footer>
  `
})
export class LayoutComponent {}
```

```html
<!-- Parent usage -->
<app-layout>
  <div header>
    <h1>My App Header</h1>
    <nav>Home | About | Contact</nav>
  </div>

  <p>This goes into the default slot (main content)</p>
  <p>So does this paragraph</p>

  <div footer>
    <p>&copy; 2026 My App</p>
  </div>
</app-layout>
```

### React Equivalent (Named Props)
```tsx
interface LayoutProps {
  header: React.ReactNode;
  footer: React.ReactNode;
  children: React.ReactNode;
}

function Layout({ header, footer, children }: LayoutProps) {
  return (
    <>
      <header>{header}</header>
      <main>{children}</main>
      <footer>{footer}</footer>
    </>
  );
}

// Usage
<Layout
  header={<><h1>My App</h1><nav>...</nav></>}
  footer={<p>&copy; 2026</p>}
>
  <p>Main content here</p>
</Layout>
```

**Angular Advantage:** Content projection with selectors is more declarative — you put content inside the component tag and label it, rather than passing it as separate props.

---

## 6.7 Complete Example — Expandable Panel

### Angular
```typescript
// expandable-panel.component.ts
import { Component, Input, Output, EventEmitter } from '@angular/core';

@Component({
  selector: 'app-expandable-panel',
  standalone: true,
  template: `
    <div class="panel" [class.expanded]="isExpanded">
      <div class="panel-header" (click)="toggle()">
        <ng-content select="[panelTitle]" />
        <span class="icon">{{ isExpanded ? '▼' : '▶' }}</span>
      </div>
      @if (isExpanded) {
        <div class="panel-body">
          <ng-content />
        </div>
      }
    </div>
  `,
  styles: [`
    .panel { border: 1px solid #ddd; border-radius: 4px; margin: 8px 0; }
    .panel-header { padding: 12px; cursor: pointer; display: flex; justify-content: space-between; background: #f5f5f5; }
    .panel-body { padding: 12px; }
  `]
})
export class ExpandablePanelComponent {
  @Input() isExpanded: boolean = false;
  @Output() isExpandedChange = new EventEmitter<boolean>();

  toggle(): void {
    this.isExpanded = !this.isExpanded;
    this.isExpandedChange.emit(this.isExpanded);
  }
}
```

```html
<!-- Usage -->
<app-expandable-panel [(isExpanded)]="section1Open">
  <h3 panelTitle>Section 1 - Getting Started</h3>
  <p>Content for section 1...</p>
  <p>More details here.</p>
</app-expandable-panel>

<app-expandable-panel>
  <h3 panelTitle>Section 2 - Advanced Topics</h3>
  <p>Content for section 2...</p>
</app-expandable-panel>
```

---

## Summary

| Pattern | Angular | React |
|---------|---------|-------|
| Parent → Child | `@Input()` + `[prop]="value"` | `props` |
| Child → Parent | `@Output()` + `EventEmitter` | Callback props |
| Two-way binding | `[(prop)]` (Input + Output) | value + onChange |
| Access child | `@ViewChild()` | `useRef` + `forwardRef` |
| Slot content | `<ng-content />` | `props.children` |
| Named slots | `<ng-content select="[x]" />` | Named props |

---

## Exercise

1. Build a `Modal` component with content projection — header, body, and footer slots
2. Create a reusable `DataTable` component that takes `@Input() data` and `@Input() columns`
3. Build a `Tabs` component where each tab's content is projected

**Next Chapter:** [Lifecycle Hooks →](07-lifecycle-hooks.md)
