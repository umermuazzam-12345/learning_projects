# Chapter 09: RxJS & Observables

RxJS (Reactive Extensions for JavaScript) is **Angular's secret weapon**. It's a library for reactive programming using Observables — streams of data over time. This is the biggest conceptual shift coming from React.

---

## 9.1 What is an Observable?

Think of an Observable as a **lazy stream of values** that can emit over time.

```
Promise         → Emits ONE value, then completes
Observable      → Emits ZERO or MORE values over time

Promise:     ──────────────────|──► (single value)
Observable:  ──|──|──|──|──|──|──► (multiple values over time)
```

### Real-World Analogy
- **Promise** = Ordering food delivery (one delivery, done)
- **Observable** = Subscribing to a YouTube channel (multiple videos over time, you can unsubscribe)

---

## 9.2 Observable Basics

### Creating Observables
```typescript
import { Observable, of, from, interval, timer, fromEvent } from 'rxjs';

// of() — Emit fixed values and complete
const numbers$ = of(1, 2, 3, 4, 5);
numbers$.subscribe(val => console.log(val)); // 1, 2, 3, 4, 5

// from() — Convert array/promise/iterable to Observable
const array$ = from([10, 20, 30]);
const promise$ = from(fetch('/api/data'));

// interval() — Emit incrementing numbers at an interval
const timer$ = interval(1000); // 0, 1, 2, 3... every second

// timer() — Wait, then emit (or emit at interval after delay)
const delayed$ = timer(3000);        // Emit 0 after 3 seconds
const periodic$ = timer(1000, 5000); // Wait 1s, then every 5s

// Custom Observable
const custom$ = new Observable<string>(subscriber => {
  subscriber.next('Hello');
  subscriber.next('World');
  setTimeout(() => {
    subscriber.next('Delayed message');
    subscriber.complete();
  }, 2000);
});
```

**The `$` suffix** is a naming convention for Observable variables — not required but widely used in Angular.

### Subscribing
```typescript
const numbers$ = of(1, 2, 3);

// Subscribe with observer object
numbers$.subscribe({
  next: (value) => console.log('Value:', value),
  error: (err) => console.error('Error:', err),
  complete: () => console.log('Done!')
});

// Or shorthand (just the next callback)
numbers$.subscribe(value => console.log(value));
```

### React Equivalent
```tsx
// React doesn't have Observables — you use Promises + useEffect
useEffect(() => {
  fetch('/api/data')
    .then(res => res.json())
    .then(data => setData(data))
    .catch(err => setError(err));
}, []);
```

---

## 9.3 Key RxJS Operators

Operators transform, filter, and combine Observables using the `pipe()` method.

### map — Transform values
```typescript
import { of } from 'rxjs';
import { map } from 'rxjs/operators';

const numbers$ = of(1, 2, 3, 4, 5);

numbers$.pipe(
  map(n => n * 10)
).subscribe(val => console.log(val));
// 10, 20, 30, 40, 50
```

**React:** `array.map(n => n * 10)`

### filter — Filter values
```typescript
import { filter } from 'rxjs/operators';

of(1, 2, 3, 4, 5, 6).pipe(
  filter(n => n % 2 === 0)
).subscribe(val => console.log(val));
// 2, 4, 6
```

**React:** `array.filter(n => n % 2 === 0)`

### tap — Side effects (like console.log for debugging)
```typescript
import { tap } from 'rxjs/operators';

of(1, 2, 3).pipe(
  tap(val => console.log('Before:', val)),
  map(n => n * 10),
  tap(val => console.log('After:', val))
).subscribe();
// Before: 1, After: 10, Before: 2, After: 20, Before: 3, After: 30
```

### switchMap — Map to inner Observable, cancel previous
```typescript
import { switchMap, fromEvent } from 'rxjs';

// Example: Search as you type — cancels previous API call when new input arrives
fromEvent(searchInput, 'input').pipe(
  map(event => (event.target as HTMLInputElement).value),
  debounceTime(300),           // Wait 300ms after last keystroke
  distinctUntilChanged(),       // Only if value actually changed
  switchMap(query =>            // Cancel previous request, make new one
    this.http.get(`/api/search?q=${query}`)
  )
).subscribe(results => {
  this.searchResults = results;
});
```

**React Equivalent:**
```tsx
// In React, you'd use useEffect + AbortController
useEffect(() => {
  const controller = new AbortController();
  const timer = setTimeout(() => {
    fetch(`/api/search?q=${query}`, { signal: controller.signal })
      .then(r => r.json())
      .then(setResults);
  }, 300);
  return () => { clearTimeout(timer); controller.abort(); };
}, [query]);
```

Angular's RxJS approach is much more declarative!

### Other Common Operators

```typescript
import { debounceTime, distinctUntilChanged, take, takeUntil,
         catchError, retry, mergeMap, concatMap, combineLatest } from 'rxjs/operators';

// debounceTime — Wait for pause in emissions
input$.pipe(debounceTime(300));

// distinctUntilChanged — Skip consecutive duplicates
input$.pipe(distinctUntilChanged());

// take — Only take first N values
interval(1000).pipe(take(5)); // 0, 1, 2, 3, 4 then completes

// catchError — Handle errors
http.get('/api/data').pipe(
  catchError(err => {
    console.error('Error:', err);
    return of([]);  // Return fallback value
  })
);

// retry — Retry on error
http.get('/api/data').pipe(
  retry(3),  // Retry up to 3 times
  catchError(err => of({ error: true }))
);

// combineLatest — Combine latest values from multiple observables
combineLatest([users$, roles$, permissions$]).pipe(
  map(([users, roles, permissions]) => {
    // Process combined data
    return users.map(u => ({ ...u, role: roles[u.roleId] }));
  })
);
```

---

## 9.4 Using Observables in Components

### The Async Pipe — Best Practice

The `AsyncPipe` subscribes to an Observable in the template and automatically unsubscribes when the component is destroyed.

```typescript
import { Component } from '@angular/core';
import { AsyncPipe } from '@angular/common';
import { Observable, interval } from 'rxjs';
import { map } from 'rxjs/operators';

@Component({
  selector: 'app-timer',
  standalone: true,
  imports: [AsyncPipe],
  template: `
    <!-- async pipe subscribes and displays latest value -->
    <p>Seconds: {{ seconds$ | async }}</p>
    <p>Formatted: {{ formattedTime$ | async }}</p>

    <!-- Use with @if -->
    @if (data$ | async; as data) {
      <div>
        <h2>{{ data.title }}</h2>
        <p>{{ data.body }}</p>
      </div>
    } @else {
      <p>Loading...</p>
    }
  `
})
export class TimerComponent {
  seconds$ = interval(1000);

  formattedTime$ = this.seconds$.pipe(
    map(s => {
      const mins = Math.floor(s / 60);
      const secs = s % 60;
      return `${mins}:${secs.toString().padStart(2, '0')}`;
    })
  );

  data$: Observable<any> = new Observable(subscriber => {
    setTimeout(() => {
      subscriber.next({ title: 'Hello', body: 'World' });
    }, 2000);
  });
}
```

### Manual Subscribe (use when you need more control)
```typescript
import { Component, OnInit, OnDestroy } from '@angular/core';
import { Subscription, interval } from 'rxjs';

@Component({
  selector: 'app-manual',
  standalone: true,
  template: `<p>Count: {{ count }}</p>`
})
export class ManualComponent implements OnInit, OnDestroy {
  count: number = 0;
  private subscription!: Subscription;

  ngOnInit(): void {
    this.subscription = interval(1000).subscribe(val => {
      this.count = val;
    });
  }

  ngOnDestroy(): void {
    this.subscription.unsubscribe();  // MUST unsubscribe!
  }
}
```

**Rule:** Prefer `| async` pipe over manual subscribe. If you must subscribe manually, always unsubscribe in `ngOnDestroy`.

---

## 9.5 Subjects — Observable + Observer

A Subject is both an Observable (you can subscribe to it) AND an Observer (you can push values into it). Think of it as an event bus.

```typescript
import { Subject, BehaviorSubject, ReplaySubject } from 'rxjs';

// Subject — No initial value, only emits to current subscribers
const subject = new Subject<string>();
subject.subscribe(val => console.log('A:', val));
subject.next('Hello');    // A: Hello
subject.subscribe(val => console.log('B:', val));
subject.next('World');    // A: World, B: World
// B missed "Hello" because it subscribed after

// BehaviorSubject — Has initial value, new subscribers get latest value
const behavior = new BehaviorSubject<number>(0);
behavior.subscribe(val => console.log('A:', val));  // A: 0 (gets initial value)
behavior.next(1);  // A: 1
behavior.subscribe(val => console.log('B:', val));  // B: 1 (gets latest value)
behavior.next(2);  // A: 2, B: 2

// ReplaySubject — Replays N previous values to new subscribers
const replay = new ReplaySubject<string>(2);  // Buffer size 2
replay.next('A');
replay.next('B');
replay.next('C');
replay.subscribe(val => console.log(val));  // B, C (last 2 values)
```

---

## 9.6 Service with BehaviorSubject — Reactive State Management

This is the Angular equivalent of React's Context + useState for global state.

```typescript
// notification.service.ts
import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';
import { map } from 'rxjs/operators';

export interface Notification {
  id: number;
  message: string;
  type: 'success' | 'error' | 'info';
  timestamp: Date;
}

@Injectable({ providedIn: 'root' })
export class NotificationService {
  private notifications$ = new BehaviorSubject<Notification[]>([]);
  private nextId = 1;

  // Expose as Observable (read-only from outside)
  getNotifications(): Observable<Notification[]> {
    return this.notifications$.asObservable();
  }

  getUnreadCount(): Observable<number> {
    return this.notifications$.pipe(
      map(notifs => notifs.length)
    );
  }

  add(message: string, type: Notification['type'] = 'info'): void {
    const current = this.notifications$.getValue();
    this.notifications$.next([
      ...current,
      { id: this.nextId++, message, type, timestamp: new Date() }
    ]);
  }

  remove(id: number): void {
    const current = this.notifications$.getValue();
    this.notifications$.next(current.filter(n => n.id !== id));
  }

  clear(): void {
    this.notifications$.next([]);
  }
}
```

### Using in Components

```typescript
// notification-list.component.ts
import { Component } from '@angular/core';
import { AsyncPipe } from '@angular/common';
import { NotificationService } from '../services/notification.service';

@Component({
  selector: 'app-notification-list',
  standalone: true,
  imports: [AsyncPipe],
  template: `
    @for (notif of notifications$ | async; track notif.id) {
      <div class="notification" [class]="notif.type">
        <span>{{ notif.message }}</span>
        <button (click)="dismiss(notif.id)">×</button>
      </div>
    } @empty {
      <p>No notifications</p>
    }
  `
})
export class NotificationListComponent {
  notifications$ = this.notifService.getNotifications();

  constructor(private notifService: NotificationService) {}

  dismiss(id: number): void {
    this.notifService.remove(id);
  }
}
```

```typescript
// navbar.component.ts — shows badge count
@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [AsyncPipe],
  template: `
    <nav>
      <span>My App</span>
      <span class="badge">{{ unreadCount$ | async }}</span>
    </nav>
  `
})
export class NavbarComponent {
  unreadCount$ = this.notifService.getUnreadCount();
  constructor(private notifService: NotificationService) {}
}
```

### React Equivalent (Zustand)
```tsx
// React would need a state management library
const useNotificationStore = create((set) => ({
  notifications: [],
  add: (message, type) => set(state => ({
    notifications: [...state.notifications, { id: Date.now(), message, type }]
  })),
  remove: (id) => set(state => ({
    notifications: state.notifications.filter(n => n.id !== id)
  })),
}));

function NotificationList() {
  const notifications = useNotificationStore(s => s.notifications);
  const remove = useNotificationStore(s => s.remove);
  return notifications.map(n => (
    <div key={n.id}>{n.message} <button onClick={() => remove(n.id)}>×</button></div>
  ));
}
```

---

## 9.7 Common RxJS Patterns in Angular

### Pattern 1: takeUntilDestroyed (Modern Cleanup)
```typescript
import { Component, inject, DestroyRef } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { interval } from 'rxjs';

@Component({
  selector: 'app-modern',
  standalone: true,
  template: `<p>{{ count }}</p>`
})
export class ModernComponent {
  count = 0;
  private destroyRef = inject(DestroyRef);

  constructor() {
    // Automatically unsubscribes when component is destroyed!
    interval(1000).pipe(
      takeUntilDestroyed(this.destroyRef)
    ).subscribe(val => {
      this.count = val;
    });
  }
}
```

### Pattern 2: Combining Multiple Observables
```typescript
import { combineLatest } from 'rxjs';
import { map } from 'rxjs/operators';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [AsyncPipe],
  template: `
    @if (viewModel$ | async; as vm) {
      <h1>Welcome, {{ vm.userName }}</h1>
      <p>{{ vm.orderCount }} orders</p>
      <p>{{ vm.notificationCount }} notifications</p>
    }
  `
})
export class DashboardComponent {
  private userService = inject(UserService);
  private orderService = inject(OrderService);
  private notifService = inject(NotificationService);

  // Combine multiple observables into one view model
  viewModel$ = combineLatest([
    this.userService.currentUser$,
    this.orderService.getOrderCount(),
    this.notifService.getUnreadCount()
  ]).pipe(
    map(([user, orderCount, notificationCount]) => ({
      userName: user.name,
      orderCount,
      notificationCount
    }))
  );
}
```

---

## Summary

| Concept | RxJS/Angular | React Equivalent |
|---------|-------------|-----------------|
| Data stream | `Observable` | Promise / useState |
| Subscribe | `.subscribe()` | `.then()` / useEffect |
| Auto-subscribe in template | `\| async` pipe | N/A (manual) |
| Transform stream | `pipe(map(...))` | `.then(data => ...)` |
| Cancel previous | `switchMap` | AbortController |
| Shared state stream | `BehaviorSubject` | useState / Zustand |
| Emit events | `Subject.next()` | setState / dispatch |
| Cleanup | `unsubscribe()` / `takeUntilDestroyed` | useEffect cleanup |
| Combine streams | `combineLatest` | Multiple useEffects |
| Debounce | `debounceTime(300)` | setTimeout in useEffect |

---

## Exercise

1. Create a `SearchService` with a BehaviorSubject that emits search results as the user types (with debounce)
2. Build a real-time clock component using `interval` and the `async` pipe
3. Create a notification toast system using Subject

**Next Chapter:** [Routing & Navigation →](10-routing-and-navigation.md)
