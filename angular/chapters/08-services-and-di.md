# Chapter 08: Services & Dependency Injection

Services are Angular's way of sharing data and logic across components. Dependency Injection (DI) is how Angular delivers those services to components that need them. This is one of Angular's most powerful features.

---

## 8.1 What is a Service?

A service is just a class that handles logic that doesn't belong in a component — API calls, business logic, shared state, utility functions.

```
┌─────────────────────────────────────────────┐
│  React                 │  Angular           │
├────────────────────────┼────────────────────┤
│  Context + Provider    │  Service + DI      │
│  Custom hooks          │  Service methods   │
│  Redux store           │  Service state     │
│  Axios instance        │  HttpClient in svc │
└────────────────────────┴────────────────────┘
```

---

## 8.2 Creating a Service

```bash
# CLI generates a service
ng generate service services/user
# Creates:
#   src/app/services/user.service.ts
#   src/app/services/user.service.spec.ts
```

### Angular
```typescript
// user.service.ts
import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'    // Singleton — available everywhere in the app
})
export class UserService {
  private users = [
    { id: 1, name: 'Alice', email: 'alice@example.com', role: 'admin' },
    { id: 2, name: 'Bob', email: 'bob@example.com', role: 'editor' },
    { id: 3, name: 'Charlie', email: 'charlie@example.com', role: 'viewer' },
  ];

  getUsers() {
    return this.users;
  }

  getUserById(id: number) {
    return this.users.find(u => u.id === id);
  }

  addUser(user: any) {
    this.users.push({ ...user, id: this.users.length + 1 });
  }

  deleteUser(id: number) {
    this.users = this.users.filter(u => u.id !== id);
  }
}
```

### Using the Service in a Component
```typescript
import { Component, OnInit } from '@angular/core';
import { UserService } from '../services/user.service';

@Component({
  selector: 'app-user-list',
  standalone: true,
  template: `
    <h2>Users ({{ users.length }})</h2>
    @for (user of users; track user.id) {
      <div class="user-card">
        <strong>{{ user.name }}</strong> — {{ user.email }}
        <button (click)="removeUser(user.id)">Remove</button>
      </div>
    }
  `
})
export class UserListComponent implements OnInit {
  users: any[] = [];

  // DI: Angular injects the service via the constructor
  constructor(private userService: UserService) {}

  ngOnInit(): void {
    this.users = this.userService.getUsers();
  }

  removeUser(id: number): void {
    this.userService.deleteUser(id);
    this.users = this.userService.getUsers();
  }
}
```

**Key:** `private userService: UserService` in the constructor — Angular sees the type and automatically creates/injects the service instance. No `new UserService()` needed!

### React Equivalent (Context)
```tsx
// React doesn't have DI — you use Context or custom hooks

// UserContext.tsx
const UserContext = createContext<UserService | null>(null);

function UserProvider({ children }: { children: React.ReactNode }) {
  const service = useMemo(() => new UserService(), []);
  return <UserContext.Provider value={service}>{children}</UserContext.Provider>;
}

// Custom hook
function useUserService() {
  const context = useContext(UserContext);
  if (!context) throw new Error('Must be used within UserProvider');
  return context;
}

// Component
function UserList() {
  const userService = useUserService();
  const [users, setUsers] = useState(userService.getUsers());

  const removeUser = (id: number) => {
    userService.deleteUser(id);
    setUsers(userService.getUsers());
  };

  return (
    <>
      {users.map(user => (
        <div key={user.id}>
          <strong>{user.name}</strong>
          <button onClick={() => removeUser(user.id)}>Remove</button>
        </div>
      ))}
    </>
  );
}
```

**Angular Advantage:** No Provider wrappers, no Context boilerplate, no custom hooks. Just inject and use.

---

## 8.3 Understanding `providedIn: 'root'`

```typescript
@Injectable({
  providedIn: 'root'    // ← This is the key
})
```

This means:
- **Singleton** — One instance shared across the entire app
- **Tree-shakeable** — If no component uses it, it's removed from the bundle
- **No manual registration** — Just inject and Angular finds it

### Other Provider Scopes

```typescript
// Available everywhere (most common)
@Injectable({ providedIn: 'root' })
export class GlobalService {}

// Available only within a specific component and its children
@Component({
  selector: 'app-feature',
  providers: [FeatureService],  // New instance for this component tree
  template: `...`
})
export class FeatureComponent {}

// Available only within a lazy-loaded module
@Injectable({ providedIn: 'any' })  // Each lazy module gets its own instance
export class LazyService {}
```

---

## 8.4 Service with State — Shared Data Store

### Angular
```typescript
// cart.service.ts
import { Injectable } from '@angular/core';

interface CartItem {
  id: number;
  name: string;
  price: number;
  quantity: number;
}

@Injectable({ providedIn: 'root' })
export class CartService {
  private items: CartItem[] = [];

  getItems(): CartItem[] {
    return this.items;
  }

  addItem(product: { id: number; name: string; price: number }): void {
    const existing = this.items.find(i => i.id === product.id);
    if (existing) {
      existing.quantity++;
    } else {
      this.items.push({ ...product, quantity: 1 });
    }
  }

  removeItem(id: number): void {
    this.items = this.items.filter(i => i.id !== id);
  }

  getTotal(): number {
    return this.items.reduce((sum, item) => sum + item.price * item.quantity, 0);
  }

  getItemCount(): number {
    return this.items.reduce((sum, item) => sum + item.quantity, 0);
  }

  clearCart(): void {
    this.items = [];
  }
}
```

### Multiple Components Sharing the Service

```typescript
// product-list.component.ts — adds items
@Component({
  selector: 'app-product-list',
  standalone: true,
  template: `
    <h2>Products</h2>
    @for (product of products; track product.id) {
      <div class="product">
        <span>{{ product.name }} — \${{ product.price }}</span>
        <button (click)="addToCart(product)">Add to Cart</button>
      </div>
    }
  `
})
export class ProductListComponent {
  products = [
    { id: 1, name: 'Laptop', price: 999 },
    { id: 2, name: 'Mouse', price: 29 },
    { id: 3, name: 'Keyboard', price: 79 },
  ];

  constructor(private cartService: CartService) {}

  addToCart(product: any): void {
    this.cartService.addItem(product);
  }
}
```

```typescript
// cart-summary.component.ts — displays cart
@Component({
  selector: 'app-cart-summary',
  standalone: true,
  template: `
    <div class="cart">
      <h3>Cart ({{ itemCount }} items)</h3>
      @for (item of items; track item.id) {
        <div>
          {{ item.name }} x{{ item.quantity }} — \${{ item.price * item.quantity }}
          <button (click)="remove(item.id)">×</button>
        </div>
      }
      <p><strong>Total: \${{ total }}</strong></p>
    </div>
  `
})
export class CartSummaryComponent {
  constructor(private cartService: CartService) {}

  get items() { return this.cartService.getItems(); }
  get total() { return this.cartService.getTotal(); }
  get itemCount() { return this.cartService.getItemCount(); }

  remove(id: number): void {
    this.cartService.removeItem(id);
  }
}
```

**Both components share the same `CartService` instance because of `providedIn: 'root'`.**

### React Equivalent
```tsx
// In React, you'd need Context or a state management library (Redux, Zustand)
// Or lift state to a common parent — which gets messy at scale

// With Zustand (most Angular-like approach):
const useCartStore = create((set, get) => ({
  items: [],
  addItem: (product) => set(state => ({ items: [...state.items, product] })),
  getTotal: () => get().items.reduce((sum, i) => sum + i.price, 0),
}));

// Any component:
function ProductList() {
  const addItem = useCartStore(state => state.addItem);
  // ...
}
```

---

## 8.5 Service Injecting Another Service

Services can depend on other services:

```typescript
// logger.service.ts
@Injectable({ providedIn: 'root' })
export class LoggerService {
  log(message: string): void {
    console.log(`[LOG ${new Date().toISOString()}]: ${message}`);
  }

  error(message: string): void {
    console.error(`[ERROR ${new Date().toISOString()}]: ${message}`);
  }
}
```

```typescript
// api.service.ts
@Injectable({ providedIn: 'root' })
export class ApiService {
  // Service injects another service!
  constructor(private logger: LoggerService) {}

  fetchData(url: string): any {
    this.logger.log(`Fetching: ${url}`);
    // ... actual fetch logic
    return { data: 'mock data' };
  }
}
```

```typescript
// user.service.ts
@Injectable({ providedIn: 'root' })
export class UserService {
  // Injects both services
  constructor(
    private api: ApiService,
    private logger: LoggerService
  ) {}

  getUsers() {
    this.logger.log('Getting users');
    return this.api.fetchData('/api/users');
  }
}
```

**This is Dependency Injection at its finest — services are composable and testable.**

---

## 8.6 The `inject()` Function — Modern Alternative

Angular 14+ introduced the `inject()` function as an alternative to constructor injection:

```typescript
import { Component, inject } from '@angular/core';
import { UserService } from '../services/user.service';

@Component({
  selector: 'app-user-list',
  standalone: true,
  template: `...`
})
export class UserListComponent {
  // Modern way — no constructor needed!
  private userService = inject(UserService);

  users = this.userService.getUsers();
}
```

```typescript
// Also works in services
@Injectable({ providedIn: 'root' })
export class UserService {
  private api = inject(ApiService);
  private logger = inject(LoggerService);

  getUsers() {
    this.logger.log('Getting users');
    return this.api.fetchData('/api/users');
  }
}
```

**Advantage:** Cleaner syntax, especially when you have many dependencies. Also works in functions (not just classes).

---

## 8.7 Providing Different Implementations

DI allows you to swap implementations easily — great for testing or environment-specific logic.

```typescript
// Abstract service
export abstract class StorageService {
  abstract getItem(key: string): string | null;
  abstract setItem(key: string, value: string): void;
}

// Real implementation
@Injectable()
export class LocalStorageService extends StorageService {
  getItem(key: string): string | null {
    return localStorage.getItem(key);
  }
  setItem(key: string, value: string): void {
    localStorage.setItem(key, value);
  }
}

// In-memory implementation (for testing or SSR)
@Injectable()
export class InMemoryStorageService extends StorageService {
  private store = new Map<string, string>();
  getItem(key: string): string | null {
    return this.store.get(key) ?? null;
  }
  setItem(key: string, value: string): void {
    this.store.set(key, value);
  }
}

// Provide in app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    { provide: StorageService, useClass: LocalStorageService }
    // Swap to InMemoryStorageService for testing!
  ]
};
```

---

## Summary

| Concept | Angular | React |
|---------|---------|-------|
| Shared logic | `@Injectable()` service | Context + hooks / stores |
| Providing | `providedIn: 'root'` (auto) | `<Provider>` wrapper |
| Consuming | Constructor injection / `inject()` | `useContext()` / hooks |
| Singleton | Default with `providedIn: 'root'` | Depends on Provider placement |
| Service → Service | Just inject (DI chain) | Hook composition |
| Swapping impl | `{ provide: X, useClass: Y }` | Different Provider values |
| Testing | Inject mock service | Mock Context / store |

---

## Exercise

1. Create a `ThemeService` that manages dark/light mode across the app
2. Build a `NotificationService` with methods to add/remove/get notifications, used by multiple components
3. Create a `LocalStorageService` that wraps `localStorage` with type-safe methods

**Next Chapter:** [RxJS & Observables →](09-rxjs-and-observables.md)
