# Chapter 03: Data Binding

Data binding is how Angular connects your component class (logic) to the template (view). Angular has **four types of data binding**, while React primarily uses one-way data flow.

---

## 3.1 The Four Types of Data Binding

```
┌──────────────────────────────────────────────┐
│              DATA BINDING TYPES              │
├──────────────────────────────────────────────┤
│                                              │
│  1. Interpolation      {{ value }}           │
│     Component → Template (one-way)           │
│                                              │
│  2. Property Binding   [property]="value"    │
│     Component → Template (one-way)           │
│                                              │
│  3. Event Binding      (event)="handler()"   │
│     Template → Component (one-way)           │
│                                              │
│  4. Two-Way Binding    [(ngModel)]="value"   │
│     Component ↔ Template (two-way)           │
│                                              │
└──────────────────────────────────────────────┘
```

---

## 3.2 Interpolation — `{{ }}`

Displays component data in the template. Only works for **string-coercible values**.

### Angular
```typescript
@Component({
  selector: 'app-profile',
  standalone: true,
  template: `
    <h1>{{ fullName }}</h1>
    <p>Age: {{ age }}</p>
    <p>Joined: {{ joinDate }}</p>

    <!-- Expressions work too -->
    <p>Birth Year: {{ 2026 - age }}</p>
    <p>Full Name Length: {{ fullName.length }}</p>
    <p>Uppercase: {{ fullName.toUpperCase() }}</p>

    <!-- Ternary expressions -->
    <p>{{ age >= 18 ? 'Adult' : 'Minor' }}</p>

    <!-- Method calls -->
    <p>{{ getGreeting() }}</p>

    <!-- CANNOT do: assignments, new, chaining with ; -->
    <!-- These will ERROR: -->
    <!-- {{ age = 30 }} -->
    <!-- {{ new Date() }} -->
  `
})
export class ProfileComponent {
  fullName: string = 'John Doe';
  age: number = 25;
  joinDate: string = '2024-01-15';

  getGreeting(): string {
    return `Hello, I'm ${this.fullName}!`;
  }
}
```

### React Equivalent
```tsx
function Profile() {
  const fullName = 'John Doe';
  const age = 25;
  const joinDate = '2024-01-15';

  const getGreeting = () => `Hello, I'm ${fullName}!`;

  return (
    <>
      <h1>{fullName}</h1>
      <p>Age: {age}</p>
      <p>Joined: {joinDate}</p>
      <p>Birth Year: {2026 - age}</p>
      <p>Full Name Length: {fullName.length}</p>
      <p>Uppercase: {fullName.toUpperCase()}</p>
      <p>{age >= 18 ? 'Adult' : 'Minor'}</p>
      <p>{getGreeting()}</p>
    </>
  );
}
```

Almost identical — just `{{ }}` vs `{ }`.

---

## 3.3 Property Binding — `[property]`

Binds a component property to an HTML element property or directive input.

### Angular
```typescript
@Component({
  selector: 'app-demo',
  standalone: true,
  template: `
    <!-- Bind to native HTML properties -->
    <img [src]="avatarUrl" [alt]="username">
    <button [disabled]="isSubmitting">Submit</button>
    <input [value]="searchTerm" [placeholder]="hint">
    <div [hidden]="!showDetails">Secret details here</div>

    <!-- Bind to CSS classes -->
    <div [class.active]="isActive">Tab 1</div>
    <div [class.error]="hasError">Form Field</div>
    <div [class]="dynamicClasses">Multiple classes</div>

    <!-- Bind to inline styles -->
    <div [style.color]="textColor">Colored text</div>
    <div [style.fontSize.px]="fontSize">Sized text</div>
    <div [style.background-color]="bgColor">Background</div>

    <!-- Bind to ARIA attributes -->
    <button [attr.aria-label]="buttonLabel">×</button>
    <div [attr.role]="role">Accessible div</div>
  `
})
export class DemoComponent {
  avatarUrl: string = 'https://example.com/avatar.jpg';
  username: string = 'john_doe';
  isSubmitting: boolean = false;
  searchTerm: string = '';
  hint: string = 'Search...';
  showDetails: boolean = false;
  isActive: boolean = true;
  hasError: boolean = false;
  dynamicClasses: string = 'card highlight';
  textColor: string = 'navy';
  fontSize: number = 18;
  bgColor: string = '#f0f0f0';
  buttonLabel: string = 'Close dialog';
  role: string = 'button';
}
```

### React Equivalent
```tsx
function Demo() {
  const isActive = true;
  const fontSize = 18;

  return (
    <>
      <img src={avatarUrl} alt={username} />
      <button disabled={isSubmitting}>Submit</button>
      <div className={isActive ? 'active' : ''}>Tab 1</div>
      <div style={{ color: 'navy', fontSize: `${fontSize}px` }}>Text</div>
      <button aria-label={buttonLabel}>×</button>
    </>
  );
}
```

### Property Binding vs Interpolation

```html
<!-- These two are equivalent: -->
<img src="{{ avatarUrl }}">
<img [src]="avatarUrl">

<!-- But property binding is REQUIRED for non-string values: -->
<button [disabled]="true">     ✅ boolean value
<button disabled="true">       ❌ this is the STRING "true", not boolean
```

**Rule:** Use property binding `[prop]` when binding non-string values (booleans, numbers, objects). Use interpolation `{{ }}` for simple string display.

---

## 3.4 Event Binding — `(event)`

Listens for DOM events and calls component methods.

### Angular
```typescript
@Component({
  selector: 'app-events',
  standalone: true,
  template: `
    <!-- Basic click -->
    <button (click)="onClick()">Click Me</button>

    <!-- With event object ($event) -->
    <input (input)="onInput($event)" placeholder="Type here...">

    <!-- Keyboard events -->
    <input (keyup.enter)="onEnter()" placeholder="Press Enter">
    <input (keydown.escape)="onEscape()">
    <input (keyup.control.s)="onSave()">

    <!-- Mouse events -->
    <div (mouseenter)="onMouseEnter()"
         (mouseleave)="onMouseLeave()"
         [class.hovered]="isHovered">
      Hover over me!
    </div>

    <!-- Form events -->
    <form (submit)="onSubmit($event)">
      <input (focus)="onFocus()" (blur)="onBlur()">
      <button type="submit">Submit</button>
    </form>

    <!-- Inline statements (simple ones) -->
    <button (click)="count = count + 1">Count: {{ count }}</button>
  `
})
export class EventsComponent {
  isHovered: boolean = false;
  count: number = 0;

  onClick(): void {
    console.log('Clicked!');
  }

  onInput(event: Event): void {
    const input = event.target as HTMLInputElement;
    console.log('Input value:', input.value);
  }

  onEnter(): void {
    console.log('Enter pressed!');
  }

  onEscape(): void {
    console.log('Escape pressed!');
  }

  onSave(): void {
    console.log('Ctrl+S pressed!');
  }

  onMouseEnter(): void {
    this.isHovered = true;
  }

  onMouseLeave(): void {
    this.isHovered = false;
  }

  onSubmit(event: Event): void {
    event.preventDefault();
    console.log('Form submitted!');
  }

  onFocus(): void { console.log('Focused'); }
  onBlur(): void { console.log('Blurred'); }
}
```

### React Equivalent
```tsx
function Events() {
  const [isHovered, setIsHovered] = useState(false);
  const [count, setCount] = useState(0);

  return (
    <>
      <button onClick={() => console.log('Clicked!')}>Click Me</button>

      <input onChange={(e) => console.log(e.target.value)} />

      {/* React doesn't have keyup.enter — you filter manually */}
      <input onKeyUp={(e) => e.key === 'Enter' && onEnter()} />

      <div
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
        className={isHovered ? 'hovered' : ''}
      >
        Hover over me!
      </div>

      <button onClick={() => setCount(c => c + 1)}>Count: {count}</button>
    </>
  );
}
```

**Angular Advantage:** The `(keyup.enter)`, `(keydown.escape)`, `(keyup.control.s)` syntax is much cleaner than React's manual key filtering!

---

## 3.5 Two-Way Binding — `[(ngModel)]`

This is the **big one** that React doesn't have natively. Two-way binding keeps the component property and the input value in sync automatically.

### Angular
```typescript
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';  // Required!

@Component({
  selector: 'app-two-way',
  standalone: true,
  imports: [FormsModule],      // Must import FormsModule for ngModel
  template: `
    <h2>Two-Way Binding Demo</h2>

    <!-- Two-way binding: input ↔ property stay in sync -->
    <input [(ngModel)]="name" placeholder="Enter your name">
    <p>Hello, {{ name }}!</p>

    <!-- Works with different input types -->
    <input type="number" [(ngModel)]="age">
    <p>Age: {{ age }}</p>

    <select [(ngModel)]="color">
      <option value="red">Red</option>
      <option value="blue">Blue</option>
      <option value="green">Green</option>
    </select>
    <p [style.color]="color">Selected color: {{ color }}</p>

    <input type="checkbox" [(ngModel)]="agreed">
    <label>I agree to terms</label>
    <p>Agreed: {{ agreed }}</p>

    <textarea [(ngModel)]="bio" rows="3"></textarea>
    <p>Bio: {{ bio }}</p>
  `
})
export class TwoWayComponent {
  name: string = '';
  age: number = 25;
  color: string = 'blue';
  agreed: boolean = false;
  bio: string = '';
}
```

### React Equivalent (Controlled Components)
```tsx
function TwoWay() {
  const [name, setName] = useState('');
  const [age, setAge] = useState(25);
  const [color, setColor] = useState('blue');
  const [agreed, setAgreed] = useState(false);
  const [bio, setBio] = useState('');

  return (
    <>
      <input value={name} onChange={(e) => setName(e.target.value)} />
      <p>Hello, {name}!</p>

      <input type="number" value={age} onChange={(e) => setAge(+e.target.value)} />
      <p>Age: {age}</p>

      <select value={color} onChange={(e) => setColor(e.target.value)}>
        <option value="red">Red</option>
        <option value="blue">Blue</option>
        <option value="green">Green</option>
      </select>
      <p style={{ color }}>Selected color: {color}</p>

      <input type="checkbox" checked={agreed} onChange={(e) => setAgreed(e.target.checked)} />
      <label>I agree to terms</label>

      <textarea value={bio} onChange={(e) => setBio(e.target.value)} rows={3} />
    </>
  );
}
```

**Comparison:**
- Angular: One line — `[(ngModel)]="name"` — done!
- React: Need `value={name}` AND `onChange={(e) => setName(e.target.value)}` — every time!

`[(ngModel)]` is syntactic sugar (called "banana in a box" 🍌📦) that combines property binding `[ngModel]` and event binding `(ngModelChange)`:

```html
<!-- These are equivalent: -->
<input [(ngModel)]="name">
<input [ngModel]="name" (ngModelChange)="name = $event">
```

---

## 3.6 Understanding `[(ngModel)]` — The Banana in a Box

The syntax `[()]` is called "banana in a box" because the parentheses `()` look like a banana inside the square brackets `[]` (the box).

```
[(ngModel)]
 ↑↑     ↑↑
 │└─────┘│
 │ banana │
 └───box──┘
```

It's shorthand for:
1. `[ngModel]="property"` — Property binding (component → template)
2. `(ngModelChange)="property = $event"` — Event binding (template → component)

You can create your own two-way binding on custom components:

```typescript
// Custom two-way binding
@Component({
  selector: 'app-sizer',
  standalone: true,
  template: `
    <button (click)="decrease()">-</button>
    <span>{{ size }}px</span>
    <button (click)="increase()">+</button>
  `
})
export class SizerComponent {
  @Input() size: number = 14;
  @Output() sizeChange = new EventEmitter<number>();  // Must be propertyName + "Change"

  decrease(): void {
    this.size--;
    this.sizeChange.emit(this.size);
  }

  increase(): void {
    this.size++;
    this.sizeChange.emit(this.size);
  }
}

// Usage with two-way binding:
// <app-sizer [(size)]="fontSize"></app-sizer>
```

---

## 3.7 Class and Style Binding — Deep Dive

### Single Class Binding
```html
<!-- Add/remove 'active' class based on boolean -->
<div [class.active]="isActive">Tab</div>
<div [class.error]="hasError">Field</div>
<div [class.disabled]="!isEnabled">Button</div>
```

### Multiple Classes
```html
<!-- Object syntax (like Vue/Angular specific) -->
<div [ngClass]="{
  'active': isActive,
  'error': hasError,
  'large': size === 'lg'
}">Styled div</div>

<!-- Array syntax -->
<div [ngClass]="['card', isActive ? 'active' : '', theme]">Card</div>
```

**Note:** To use `ngClass`, import `NgClass` from `@angular/common`:
```typescript
import { NgClass } from '@angular/common';

@Component({
  imports: [NgClass],
  // ...
})
```

### Style Binding
```html
<!-- Single style -->
<div [style.color]="'red'">Red text</div>
<div [style.fontSize.px]="20">20px text</div>
<div [style.width.%]="50">Half width</div>

<!-- Multiple styles -->
<div [ngStyle]="{
  'color': textColor,
  'font-size': fontSize + 'px',
  'background-color': isHighlighted ? 'yellow' : 'transparent'
}">Styled</div>
```

### React Equivalent
```tsx
// React uses className and style objects
<div className={`card ${isActive ? 'active' : ''} ${theme}`}>Card</div>
<div style={{ color: 'red', fontSize: '20px', width: '50%' }}>Styled</div>

// Or with a library like clsx:
<div className={clsx('card', { active: isActive, error: hasError })}>Card</div>
```

---

## 3.8 Practical Example — Search Filter

### Angular
```typescript
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-search',
  standalone: true,
  imports: [FormsModule],
  template: `
    <div class="search-app">
      <input [(ngModel)]="searchTerm"
             placeholder="Search fruits..."
             (keyup.escape)="searchTerm = ''">

      <p>Searching for: "{{ searchTerm }}"</p>
      <p>Found {{ filteredFruits.length }} results</p>

      <ul>
        @for (fruit of filteredFruits; track fruit) {
          <li [class.highlight]="fruit.toLowerCase() === searchTerm.toLowerCase()">
            {{ fruit }}
          </li>
        }
      </ul>
    </div>
  `
})
export class SearchComponent {
  searchTerm: string = '';

  fruits: string[] = [
    'Apple', 'Banana', 'Cherry', 'Date', 'Elderberry',
    'Fig', 'Grape', 'Honeydew', 'Kiwi', 'Lemon'
  ];

  get filteredFruits(): string[] {
    if (!this.searchTerm) return this.fruits;
    return this.fruits.filter(fruit =>
      fruit.toLowerCase().includes(this.searchTerm.toLowerCase())
    );
  }
}
```

**Note:** `get filteredFruits()` is a TypeScript **getter** — it acts like a computed property. Every time `searchTerm` changes, Angular re-evaluates it during change detection.

### React Equivalent
```tsx
import { useState, useMemo } from 'react';

function Search() {
  const [searchTerm, setSearchTerm] = useState('');
  const fruits = ['Apple', 'Banana', 'Cherry', 'Date', 'Elderberry',
                  'Fig', 'Grape', 'Honeydew', 'Kiwi', 'Lemon'];

  const filteredFruits = useMemo(() => {
    if (!searchTerm) return fruits;
    return fruits.filter(fruit =>
      fruit.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [searchTerm]);

  return (
    <div>
      <input
        value={searchTerm}
        onChange={(e) => setSearchTerm(e.target.value)}
        onKeyDown={(e) => e.key === 'Escape' && setSearchTerm('')}
        placeholder="Search fruits..."
      />
      <p>Searching for: "{searchTerm}"</p>
      <p>Found {filteredFruits.length} results</p>
      <ul>
        {filteredFruits.map(fruit => (
          <li key={fruit} className={
            fruit.toLowerCase() === searchTerm.toLowerCase() ? 'highlight' : ''
          }>
            {fruit}
          </li>
        ))}
      </ul>
    </div>
  );
}
```

---

## Summary

| Binding Type | Angular Syntax | Direction | React Equivalent |
|-------------|---------------|-----------|-----------------|
| Interpolation | `{{ value }}` | Component → View | `{value}` |
| Property | `[prop]="value"` | Component → View | `prop={value}` |
| Event | `(event)="handler()"` | View → Component | `onEvent={handler}` |
| Two-Way | `[(ngModel)]="value"` | Both directions | `value` + `onChange` |
| Class | `[class.name]="bool"` | Component → View | `className={...}` |
| Style | `[style.prop]="val"` | Component → View | `style={{...}}` |

---

## Exercise

1. Build a "Temperature Converter" — input Celsius, display Fahrenheit (and vice versa) using two-way binding
2. Create a "Character Counter" textarea with `[(ngModel)]` that shows remaining characters
3. Build a dynamic style editor — inputs for color, font-size, background that update a preview div in real-time

**Next Chapter:** [Directives →](04-directives.md)
