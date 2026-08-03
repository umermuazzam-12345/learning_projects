# Chapter 07: Lifecycle Hooks

Angular components have a lifecycle — from creation to destruction. Lifecycle hooks let you tap into key moments, just like React's `useEffect`.

---

## 7.1 The Lifecycle — Overview

```
┌─────────────────────────────────────────┐
│           ANGULAR LIFECYCLE             │
│                                         │
│  1. constructor()          (created)    │
│  2. ngOnChanges()          (@Input)     │
│  3. ngOnInit()             (initialized)│  ← Most used
│  4. ngDoCheck()            (every CD)   │
│  5. ngAfterContentInit()   (ng-content) │
│  6. ngAfterContentChecked()             │
│  7. ngAfterViewInit()      (view ready) │
│  8. ngAfterViewChecked()                │
│  9. ngOnDestroy()          (cleanup)    │  ← Most used
│                                         │
│  CD = Change Detection                  │
└─────────────────────────────────────────┘
```

### Angular vs React Lifecycle Mapping

| Angular | React Equivalent | When |
|---------|-----------------|------|
| `constructor()` | Function body (before hooks) | Component class is instantiated |
| `ngOnInit()` | `useEffect(() => {}, [])` | After first render |
| `ngOnChanges()` | `useEffect(() => {}, [dep])` | When @Input values change |
| `ngOnDestroy()` | `useEffect(() => { return cleanup }, [])` | Component removed from DOM |
| `ngAfterViewInit()` | `useEffect(() => {}, [])` + ref access | After view (and children) rendered |
| `ngDoCheck()` | No direct equivalent | Every change detection cycle |

---

## 7.2 ngOnInit — The Most Important Hook

**When:** Called once, after the first `ngOnChanges()`. This is where you initialize data, fetch from APIs, set up subscriptions.

### Angular
```typescript
import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-user-list',
  standalone: true,
  template: `
    @if (isLoading) {
      <p>Loading users...</p>
    } @else {
      @for (user of users; track user.id) {
        <div>{{ user.name }}</div>
      } @empty {
        <p>No users found</p>
      }
    }
  `
})
export class UserListComponent implements OnInit {
  users: any[] = [];
  isLoading: boolean = true;

  // DON'T do heavy work in constructor!
  constructor() {
    // Only use for dependency injection
    console.log('Constructor: component created');
  }

  // DO heavy work in ngOnInit
  ngOnInit(): void {
    console.log('ngOnInit: component initialized');
    this.loadUsers();
  }

  private loadUsers(): void {
    // Simulate API call
    setTimeout(() => {
      this.users = [
        { id: 1, name: 'Alice' },
        { id: 2, name: 'Bob' },
        { id: 3, name: 'Charlie' }
      ];
      this.isLoading = false;
    }, 1000);
  }
}
```

### React Equivalent
```tsx
function UserList() {
  const [users, setUsers] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // useEffect with [] = ngOnInit
  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    // Simulate API call
    setTimeout(() => {
      setUsers([
        { id: 1, name: 'Alice' },
        { id: 2, name: 'Bob' },
      ]);
      setIsLoading(false);
    }, 1000);
  };

  if (isLoading) return <p>Loading...</p>;
  return users.map(u => <div key={u.id}>{u.name}</div>);
}
```

### constructor vs ngOnInit

```typescript
export class UserComponent implements OnInit {
  @Input() userId!: number;

  constructor() {
    // ❌ @Input values are NOT available here!
    console.log(this.userId); // undefined
  }

  ngOnInit(): void {
    // ✅ @Input values ARE available here
    console.log(this.userId); // The actual value
    this.loadUser(this.userId);
  }
}
```

**Rule:** Use `constructor` only for dependency injection. Use `ngOnInit` for initialization logic.

---

## 7.3 ngOnDestroy — Cleanup

**When:** Called just before Angular destroys the component. Clean up subscriptions, timers, event listeners.

### Angular
```typescript
import { Component, OnInit, OnDestroy } from '@angular/core';

@Component({
  selector: 'app-clock',
  standalone: true,
  template: `<p>Time: {{ currentTime }}</p>`
})
export class ClockComponent implements OnInit, OnDestroy {
  currentTime: string = '';
  private timerId: any;

  ngOnInit(): void {
    this.timerId = setInterval(() => {
      this.currentTime = new Date().toLocaleTimeString();
    }, 1000);
    console.log('Clock started');
  }

  ngOnDestroy(): void {
    clearInterval(this.timerId);
    console.log('Clock stopped — cleaned up!');
    // Also unsubscribe from observables, remove event listeners, etc.
  }
}
```

### React Equivalent
```tsx
function Clock() {
  const [currentTime, setCurrentTime] = useState('');

  useEffect(() => {
    const timerId = setInterval(() => {
      setCurrentTime(new Date().toLocaleTimeString());
    }, 1000);

    // Cleanup function = ngOnDestroy
    return () => {
      clearInterval(timerId);
      console.log('Clock stopped');
    };
  }, []);

  return <p>Time: {currentTime}</p>;
}
```

---

## 7.4 ngOnChanges — Reacting to Input Changes

**When:** Called before `ngOnInit()` and every time an `@Input()` property changes. Receives a `SimpleChanges` object with old and new values.

### Angular
```typescript
import { Component, Input, OnChanges, SimpleChanges } from '@angular/core';

@Component({
  selector: 'app-user-profile',
  standalone: true,
  template: `
    <h2>{{ userName }}</h2>
    <p>Profile loaded {{ loadCount }} times</p>
  `
})
export class UserProfileComponent implements OnChanges {
  @Input() userId!: number;
  @Input() userName: string = '';
  loadCount: number = 0;

  ngOnChanges(changes: SimpleChanges): void {
    console.log('Changes:', changes);

    // Check if userId specifically changed
    if (changes['userId']) {
      const change = changes['userId'];
      console.log('userId changed from', change.previousValue, 'to', change.currentValue);
      console.log('Is first change?', change.firstChange);

      this.loadCount++;
      this.loadUserData(change.currentValue);
    }

    // Check if userName changed
    if (changes['userName']) {
      console.log('userName changed to:', changes['userName'].currentValue);
    }
  }

  private loadUserData(id: number): void {
    console.log('Loading data for user:', id);
  }
}
```

```typescript
// Parent
@Component({
  selector: 'app-root',
  standalone: true,
  imports: [UserProfileComponent, FormsModule],
  template: `
    <input type="number" [(ngModel)]="selectedUserId">
    <app-user-profile [userId]="selectedUserId" [userName]="'User ' + selectedUserId" />
  `
})
export class AppComponent {
  selectedUserId: number = 1;
}
```

### React Equivalent
```tsx
function UserProfile({ userId, userName }: { userId: number; userName: string }) {
  const [loadCount, setLoadCount] = useState(0);

  // useEffect with [userId] = ngOnChanges for userId
  useEffect(() => {
    console.log('userId changed to:', userId);
    setLoadCount(c => c + 1);
    loadUserData(userId);
  }, [userId]);

  // useEffect with [userName] = ngOnChanges for userName
  useEffect(() => {
    console.log('userName changed to:', userName);
  }, [userName]);

  return (
    <>
      <h2>{userName}</h2>
      <p>Profile loaded {loadCount} times</p>
    </>
  );
}
```

**Key Difference:** Angular gives you `previousValue` and `currentValue` in `ngOnChanges`. React's `useEffect` doesn't — you need to track previous values manually with a ref.

---

## 7.5 ngAfterViewInit — After View is Ready

**When:** Called after the component's view (and all child views) have been fully initialized. Use this to access DOM elements or child components via `@ViewChild`.

### Angular
```typescript
import { Component, AfterViewInit, ViewChild, ElementRef } from '@angular/core';

@Component({
  selector: 'app-chart',
  standalone: true,
  template: `
    <h2>Sales Chart</h2>
    <canvas #chartCanvas width="400" height="200"></canvas>
  `
})
export class ChartComponent implements AfterViewInit {
  @ViewChild('chartCanvas') canvasRef!: ElementRef<HTMLCanvasElement>;

  ngAfterViewInit(): void {
    // Now the canvas element exists in the DOM
    const canvas = this.canvasRef.nativeElement;
    const ctx = canvas.getContext('2d');
    if (ctx) {
      // Draw something
      ctx.fillStyle = '#007bff';
      ctx.fillRect(10, 10, 100, 50);
      ctx.fillRect(120, 30, 80, 30);
      ctx.fillRect(210, 5, 120, 55);
    }
  }
}
```

### React Equivalent
```tsx
function Chart() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const ctx = canvasRef.current?.getContext('2d');
    if (ctx) {
      ctx.fillStyle = '#007bff';
      ctx.fillRect(10, 10, 100, 50);
    }
  }, []);  // Runs after first render (DOM ready)

  return <canvas ref={canvasRef} width={400} height={200} />;
}
```

---

## 7.6 ngDoCheck — Custom Change Detection

**When:** Called during every change detection cycle. Use sparingly — it runs very frequently!

```typescript
import { Component, DoCheck, Input } from '@angular/core';

@Component({
  selector: 'app-deep-check',
  standalone: true,
  template: `
    <p>Items: {{ items.length }}</p>
    <p>Change count: {{ changeCount }}</p>
  `
})
export class DeepCheckComponent implements DoCheck {
  @Input() items: string[] = [];
  private previousLength: number = 0;
  changeCount: number = 0;

  ngDoCheck(): void {
    // Angular doesn't detect changes INSIDE arrays by default
    // ngDoCheck lets you add custom detection
    if (this.items.length !== this.previousLength) {
      this.previousLength = this.items.length;
      this.changeCount++;
      console.log('Array length changed!');
    }
  }
}
```

---

## 7.7 All Hooks in Action — Execution Order

```typescript
import { Component, Input, OnInit, OnChanges, DoCheck, AfterContentInit,
         AfterContentChecked, AfterViewInit, AfterViewChecked, OnDestroy,
         SimpleChanges } from '@angular/core';

@Component({
  selector: 'app-lifecycle-demo',
  standalone: true,
  template: `
    <p>Value: {{ value }}</p>
    <ng-content />
  `
})
export class LifecycleDemoComponent implements
  OnInit, OnChanges, DoCheck, AfterContentInit,
  AfterContentChecked, AfterViewInit, AfterViewChecked, OnDestroy {

  @Input() value: string = '';

  constructor() {
    console.log('1. constructor');
  }

  ngOnChanges(changes: SimpleChanges): void {
    console.log('2. ngOnChanges', changes);
  }

  ngOnInit(): void {
    console.log('3. ngOnInit');
  }

  ngDoCheck(): void {
    console.log('4. ngDoCheck');
  }

  ngAfterContentInit(): void {
    console.log('5. ngAfterContentInit');
  }

  ngAfterContentChecked(): void {
    console.log('6. ngAfterContentChecked');
  }

  ngAfterViewInit(): void {
    console.log('7. ngAfterViewInit');
  }

  ngAfterViewChecked(): void {
    console.log('8. ngAfterViewChecked');
  }

  ngOnDestroy(): void {
    console.log('9. ngOnDestroy');
  }
}
```

**Output on first render:**
```
1. constructor
2. ngOnChanges
3. ngOnInit
4. ngDoCheck
5. ngAfterContentInit
6. ngAfterContentChecked
7. ngAfterViewInit
8. ngAfterViewChecked
```

**On subsequent @Input changes:**
```
2. ngOnChanges
4. ngDoCheck
6. ngAfterContentChecked
8. ngAfterViewChecked
```

---

## 7.8 Practical Pattern — Cleanup with Subscriptions

```typescript
import { Component, OnInit, OnDestroy } from '@angular/core';
import { Subscription, interval } from 'rxjs';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  template: `
    <p>Updates: {{ updateCount }}</p>
    <p>Notifications: {{ notifications.length }}</p>
  `
})
export class DashboardComponent implements OnInit, OnDestroy {
  updateCount: number = 0;
  notifications: string[] = [];
  private subscriptions: Subscription[] = [];

  ngOnInit(): void {
    // Subscribe to multiple observables
    const timerSub = interval(5000).subscribe(() => {
      this.updateCount++;
    });

    const notifSub = interval(10000).subscribe(() => {
      this.notifications.push(`Notification at ${new Date().toLocaleTimeString()}`);
    });

    // Track all subscriptions for cleanup
    this.subscriptions.push(timerSub, notifSub);
  }

  ngOnDestroy(): void {
    // Clean up ALL subscriptions
    this.subscriptions.forEach(sub => sub.unsubscribe());
    console.log('All subscriptions cleaned up');
  }
}
```

### React Equivalent
```tsx
function Dashboard() {
  const [updateCount, setUpdateCount] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setUpdateCount(c => c + 1), 5000);
    const notifier = setInterval(() => { /* ... */ }, 10000);

    return () => {
      clearInterval(timer);
      clearInterval(notifier);
    };
  }, []);

  return <p>Updates: {updateCount}</p>;
}
```

---

## Summary

| Hook | When | React Equivalent | Common Use |
|------|------|-----------------|------------|
| `ngOnInit` | After first render | `useEffect(fn, [])` | API calls, init logic |
| `ngOnDestroy` | Before removal | `useEffect return fn` | Cleanup timers, subs |
| `ngOnChanges` | Input changes | `useEffect(fn, [dep])` | React to prop changes |
| `ngAfterViewInit` | View ready | `useEffect` + ref | DOM access, charts |
| `ngDoCheck` | Every CD cycle | None | Custom change detection |
| `constructor` | Class created | Function body | DI only |

### Rules of Thumb
1. Use `ngOnInit` for initialization (NOT constructor)
2. Use `ngOnDestroy` for cleanup (subscriptions, timers, listeners)
3. Use `ngOnChanges` to react to @Input changes
4. Use `ngAfterViewInit` for DOM manipulation
5. Avoid `ngDoCheck` unless absolutely necessary

---

## Exercise

1. Build a `StopWatch` component using `ngOnInit` and `ngOnDestroy` for timer management
2. Create a component that logs all lifecycle hooks to understand execution order
3. Build a `UserDetail` component that reloads data when the `userId` @Input changes using `ngOnChanges`

**Next Chapter:** [Services & Dependency Injection →](08-services-and-di.md)
