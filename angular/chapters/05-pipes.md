# Chapter 05: Pipes

Pipes transform data in templates. They're Angular's way of formatting display values without changing the underlying data — like a filter applied right in the HTML.

---

## 5.1 What Are Pipes?

```
Component Data  →  Pipe  →  Transformed Display
"hello world"   →  uppercase  →  "HELLO WORLD"
1234.5          →  currency   →  "$1,234.50"
new Date()      →  date       →  "Mar 28, 2026"
```

Pipes use the `|` (pipe) character in templates:

```html
{{ value | pipeName }}
{{ value | pipeName:arg1:arg2 }}
```

### React Equivalent

React has **no pipe concept**. You call formatting functions directly:

```tsx
// React — manual formatting
<p>{value.toUpperCase()}</p>
<p>{formatCurrency(1234.5)}</p>
<p>{new Date().toLocaleDateString()}</p>
```

---

## 5.2 Built-in Pipes

### uppercase / lowercase / titlecase

```typescript
import { Component } from '@angular/core';
import { UpperCasePipe, LowerCasePipe, TitleCasePipe } from '@angular/common';

@Component({
  selector: 'app-text-pipes',
  standalone: true,
  imports: [UpperCasePipe, LowerCasePipe, TitleCasePipe],
  template: `
    <p>{{ name | uppercase }}</p>         <!-- JOHN DOE -->
    <p>{{ name | lowercase }}</p>         <!-- john doe -->
    <p>{{ name | titlecase }}</p>         <!-- John Doe -->

    <!-- Chain multiple pipes -->
    <p>{{ '   hello world   ' | titlecase }}</p>  <!-- Hello World -->
  `
})
export class TextPipesComponent {
  name: string = 'john doe';
}
```

### React Equivalent
```tsx
<p>{name.toUpperCase()}</p>
<p>{name.toLowerCase()}</p>
<p>{name.replace(/\b\w/g, c => c.toUpperCase())}</p>  // No built-in titleCase
```

---

### DatePipe

```typescript
import { DatePipe } from '@angular/common';

@Component({
  selector: 'app-date-demo',
  standalone: true,
  imports: [DatePipe],
  template: `
    <p>{{ today | date }}</p>                  <!-- Mar 28, 2026 -->
    <p>{{ today | date:'short' }}</p>          <!-- 3/28/26, 10:30 AM -->
    <p>{{ today | date:'medium' }}</p>         <!-- Mar 28, 2026, 10:30:15 AM -->
    <p>{{ today | date:'long' }}</p>           <!-- March 28, 2026 at 10:30:15 AM GMT+5 -->
    <p>{{ today | date:'full' }}</p>           <!-- Saturday, March 28, 2026 at ... -->
    <p>{{ today | date:'shortDate' }}</p>      <!-- 3/28/26 -->
    <p>{{ today | date:'longDate' }}</p>       <!-- March 28, 2026 -->
    <p>{{ today | date:'shortTime' }}</p>      <!-- 10:30 AM -->

    <!-- Custom format -->
    <p>{{ today | date:'dd/MM/yyyy' }}</p>     <!-- 28/03/2026 -->
    <p>{{ today | date:'EEEE, MMMM d' }}</p>  <!-- Saturday, March 28 -->
    <p>{{ today | date:'HH:mm:ss' }}</p>       <!-- 10:30:15 -->
    <p>{{ today | date:'yyyy-MM-dd' }}</p>     <!-- 2026-03-28 -->

    <!-- With timezone -->
    <p>{{ today | date:'short':'UTC' }}</p>
  `
})
export class DateDemoComponent {
  today: Date = new Date();
}
```

### React Equivalent
```tsx
// React — you'd use Intl API or a library like date-fns
<p>{new Intl.DateTimeFormat('en-US', { dateStyle: 'medium' }).format(today)}</p>
<p>{format(today, 'dd/MM/yyyy')}</p>  // date-fns
```

**Angular Advantage:** DatePipe is built-in and very powerful. In React, you typically need `date-fns`, `dayjs`, or `moment`.

---

### DecimalPipe / CurrencyPipe / PercentPipe

```typescript
import { DecimalPipe, CurrencyPipe, PercentPipe } from '@angular/common';

@Component({
  selector: 'app-number-pipes',
  standalone: true,
  imports: [DecimalPipe, CurrencyPipe, PercentPipe],
  template: `
    <!-- DecimalPipe: {{ value | number:'minIntDigits.minFracDigits-maxFracDigits' }} -->
    <p>{{ 3.14159 | number }}</p>              <!-- 3.142 -->
    <p>{{ 3.14159 | number:'1.0-2' }}</p>      <!-- 3.14 -->
    <p>{{ 3.14159 | number:'3.1-5' }}</p>      <!-- 003.14159 -->
    <p>{{ 1234567 | number }}</p>              <!-- 1,234,567 -->

    <!-- CurrencyPipe -->
    <p>{{ 1234.5 | currency }}</p>             <!-- $1,234.50 -->
    <p>{{ 1234.5 | currency:'EUR' }}</p>       <!-- €1,234.50 -->
    <p>{{ 1234.5 | currency:'GBP':'symbol' }}</p>  <!-- £1,234.50 -->
    <p>{{ 1234.5 | currency:'INR' }}</p>       <!-- ₹1,234.50 -->
    <p>{{ 1234.5 | currency:'USD':'symbol':'1.0-0' }}</p>  <!-- $1,235 -->

    <!-- PercentPipe -->
    <p>{{ 0.75 | percent }}</p>                <!-- 75% -->
    <p>{{ 0.2567 | percent:'1.0-1' }}</p>      <!-- 25.7% -->
    <p>{{ 1.5 | percent }}</p>                 <!-- 150% -->
  `
})
export class NumberPipesComponent {}
```

### React Equivalent
```tsx
<p>{new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(1234.5)}</p>
<p>{(0.75 * 100).toFixed(0)}%</p>
```

---

### SlicePipe

```typescript
import { SlicePipe } from '@angular/common';

@Component({
  selector: 'app-slice-demo',
  standalone: true,
  imports: [SlicePipe],
  template: `
    <!-- Works on strings -->
    <p>{{ 'Hello World' | slice:0:5 }}</p>     <!-- Hello -->
    <p>{{ 'Hello World' | slice:6 }}</p>       <!-- World -->

    <!-- Works on arrays -->
    @for (item of items | slice:0:3; track item) {
      <p>{{ item }}</p>
    }
    <!-- Shows only first 3 items -->
  `
})
export class SliceDemoComponent {
  items = ['Apple', 'Banana', 'Cherry', 'Date', 'Elderberry'];
}
```

### React Equivalent
```tsx
<p>{'Hello World'.slice(0, 5)}</p>
{items.slice(0, 3).map(item => <p key={item}>{item}</p>)}
```

---

### JsonPipe (Great for Debugging!)

```typescript
import { JsonPipe } from '@angular/common';

@Component({
  selector: 'app-json-demo',
  standalone: true,
  imports: [JsonPipe],
  template: `
    <!-- Super useful for debugging objects -->
    <pre>{{ user | json }}</pre>
    <!--
    {
      "name": "John",
      "age": 30,
      "roles": ["admin", "editor"]
    }
    -->
  `
})
export class JsonDemoComponent {
  user = { name: 'John', age: 30, roles: ['admin', 'editor'] };
}
```

### React Equivalent
```tsx
<pre>{JSON.stringify(user, null, 2)}</pre>
```

---

### KeyValuePipe

```typescript
import { KeyValuePipe } from '@angular/common';

@Component({
  selector: 'app-keyvalue',
  standalone: true,
  imports: [KeyValuePipe],
  template: `
    <!-- Iterate over object properties -->
    @for (item of user | keyvalue; track item.key) {
      <p>{{ item.key }}: {{ item.value }}</p>
    }
    <!-- name: John -->
    <!-- age: 30 -->
    <!-- email: john@example.com -->

    <!-- Works with Maps too -->
    @for (item of statusMap | keyvalue; track item.key) {
      <span class="badge">{{ item.key }}: {{ item.value }}</span>
    }
  `
})
export class KeyValueComponent {
  user = { name: 'John', age: 30, email: 'john@example.com' };
  statusMap = new Map([['active', 10], ['inactive', 5], ['pending', 3]]);
}
```

### React Equivalent
```tsx
{Object.entries(user).map(([key, value]) => (
  <p key={key}>{key}: {value}</p>
))}
```

---

## 5.3 Chaining Pipes

Pipes can be chained — the output of one becomes the input of the next:

```html
<!-- Chain: date first, then uppercase -->
<p>{{ today | date:'fullDate' | uppercase }}</p>
<!-- SATURDAY, MARCH 28, 2026 -->

<!-- Chain: slice then titlecase -->
<p>{{ 'angular is awesome' | slice:0:7 | titlecase }}</p>
<!-- Angular -->
```

---

## 5.4 Creating Custom Pipes

### Angular — Custom Pipe
```typescript
// truncate.pipe.ts
import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'truncate',
  standalone: true
})
export class TruncatePipe implements PipeTransform {
  transform(value: string, limit: number = 50, ellipsis: string = '...'): string {
    if (!value) return '';
    if (value.length <= limit) return value;
    return value.substring(0, limit) + ellipsis;
  }
}
```

### Using the Custom Pipe
```typescript
import { Component } from '@angular/core';
import { TruncatePipe } from './truncate.pipe';

@Component({
  selector: 'app-demo',
  standalone: true,
  imports: [TruncatePipe],
  template: `
    <p>{{ longText | truncate }}</p>           <!-- 50 chars + ... -->
    <p>{{ longText | truncate:20 }}</p>        <!-- 20 chars + ... -->
    <p>{{ longText | truncate:30:' →' }}</p>   <!-- 30 chars + → -->
  `
})
export class DemoComponent {
  longText = 'Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor.';
}
```

### React Equivalent
```tsx
// React — just a utility function
function truncate(value: string, limit = 50, ellipsis = '...') {
  if (value.length <= limit) return value;
  return value.substring(0, limit) + ellipsis;
}

// Usage in JSX
<p>{truncate(longText)}</p>
<p>{truncate(longText, 20)}</p>
```

---

### More Custom Pipe Examples

#### Time Ago Pipe
```typescript
// time-ago.pipe.ts
import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'timeAgo',
  standalone: true
})
export class TimeAgoPipe implements PipeTransform {
  transform(value: Date | string): string {
    const date = new Date(value);
    const now = new Date();
    const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);

    if (seconds < 60) return 'Just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)} hours ago`;
    if (seconds < 604800) return `${Math.floor(seconds / 86400)} days ago`;
    return date.toLocaleDateString();
  }
}

// Usage: {{ post.createdAt | timeAgo }}
```

#### Filter Pipe
```typescript
// filter.pipe.ts
import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'filter',
  standalone: true
})
export class FilterPipe implements PipeTransform {
  transform(items: any[], field: string, value: string): any[] {
    if (!items || !value) return items;
    return items.filter(item =>
      item[field].toLowerCase().includes(value.toLowerCase())
    );
  }
}

// Usage: @for (user of users | filter:'name':searchTerm; track user.id) { ... }
```

---

## 5.5 Pure vs Impure Pipes

### Pure Pipes (Default)
- Only re-evaluated when the **input reference** changes
- Angular skips the pipe if the input hasn't changed (performance optimization)
- All built-in pipes are pure

```typescript
@Pipe({
  name: 'myPipe',
  standalone: true,
  pure: true    // This is the default
})
```

### Impure Pipes
- Re-evaluated on **every change detection cycle**
- More expensive but detects changes inside objects/arrays
- Use sparingly!

```typescript
@Pipe({
  name: 'filter',
  standalone: true,
  pure: false    // Impure — runs on every change detection
})
export class FilterPipe implements PipeTransform {
  transform(items: any[], searchTerm: string): any[] {
    if (!items || !searchTerm) return items;
    return items.filter(item =>
      item.name.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }
}
```

### React Equivalent
```tsx
// Pure pipe ≈ useMemo (only recalculates when dependencies change)
const filtered = useMemo(() =>
  items.filter(i => i.name.includes(search)),
  [items, search]
);

// Impure pipe ≈ no useMemo (recalculates every render)
const filtered = items.filter(i => i.name.includes(search));
```

---

## 5.6 AsyncPipe (Preview — Covered More in Chapter 09)

The `AsyncPipe` automatically subscribes to Observables/Promises and returns the latest value. It also unsubscribes automatically when the component is destroyed.

```typescript
import { AsyncPipe } from '@angular/common';
import { Observable, interval, map } from 'rxjs';

@Component({
  selector: 'app-async-demo',
  standalone: true,
  imports: [AsyncPipe],
  template: `
    <!-- Automatically subscribes and displays the latest value -->
    <p>Timer: {{ timer$ | async }}</p>
    <p>Promise result: {{ promiseData | async }}</p>
  `
})
export class AsyncDemoComponent {
  // Observable that emits every second
  timer$: Observable<number> = interval(1000);

  // Promise
  promiseData: Promise<string> = new Promise(resolve => {
    setTimeout(() => resolve('Data loaded!'), 2000);
  });
}
```

### React Equivalent
```tsx
// React — manual state management for async data
function AsyncDemo() {
  const [timer, setTimer] = useState(0);
  const [data, setData] = useState<string | null>(null);

  useEffect(() => {
    const id = setInterval(() => setTimer(t => t + 1), 1000);
    return () => clearInterval(id);  // Must clean up manually!
  }, []);

  useEffect(() => {
    fetchData().then(setData);
  }, []);

  return (
    <>
      <p>Timer: {timer}</p>
      <p>Data: {data}</p>
    </>
  );
}
```

**Angular Advantage:** `| async` handles subscription AND cleanup automatically. In React, you need `useEffect` with cleanup.

---

## Summary

| Pipe | Angular | React Equivalent |
|------|---------|-----------------|
| uppercase | `{{ val \| uppercase }}` | `val.toUpperCase()` |
| date | `{{ val \| date:'short' }}` | `Intl.DateTimeFormat` or `date-fns` |
| currency | `{{ val \| currency:'USD' }}` | `Intl.NumberFormat` |
| json | `{{ val \| json }}` | `JSON.stringify(val, null, 2)` |
| slice | `{{ val \| slice:0:5 }}` | `val.slice(0, 5)` |
| async | `{{ obs$ \| async }}` | `useEffect` + `useState` |
| custom | `@Pipe({ name: 'x' })` | Regular utility function |
| pure pipe | Default (memoized) | `useMemo()` |
| chaining | `val \| pipe1 \| pipe2` | `pipe2(pipe1(val))` |

---

## Exercise

1. Create a `highlight` pipe that wraps a search term in `<mark>` tags within a string
2. Create a `fileSize` pipe that converts bytes to KB/MB/GB (e.g., `1024 | fileSize` → "1 KB")
3. Create an `orderBy` pipe that sorts an array of objects by a given property

**Next Chapter:** [Component Communication →](06-component-communication.md)
