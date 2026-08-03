# Chapter 18: Deployment & Best Practices

The final chapter — how to build, optimize, and deploy Angular apps, plus patterns every Angular developer should know.

---

## 18.1 Building for Production

```bash
# Development build
ng build

# Production build (optimized)
ng build --configuration production

# Build output goes to dist/ folder
```

Production build automatically:
- **Tree-shakes** unused code
- **Minifies** JavaScript and CSS
- **AOT compiles** templates (Ahead-of-Time)
- **Generates source maps** (optional)
- **Splits code** into chunks for lazy loading

### Angular Build vs React Build

| Feature | Angular (`ng build`) | React (Vite `build`) |
|---------|---------------------|---------------------|
| Output | `dist/` | `dist/` |
| Minification | Built-in | Built-in |
| Tree-shaking | Built-in | Built-in |
| Code splitting | Automatic (lazy routes) | Manual (`React.lazy`) |
| AOT compilation | Yes (template → JS) | N/A (JSX → JS at build) |
| Bundle analysis | `ng build --stats-json` | `vite-plugin-visualizer` |

---

## 18.2 Environment Configuration

```typescript
// environment.ts (development)
export const environment = {
  production: false,
  apiUrl: 'http://localhost:3000/api',
  googleAnalyticsId: ''
};

// environment.prod.ts (production)
export const environment = {
  production: true,
  apiUrl: 'https://api.myapp.com',
  googleAnalyticsId: 'UA-123456'
};
```

```typescript
// Usage in services
import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private baseUrl = environment.apiUrl;

  getUsers() {
    return this.http.get(`${this.baseUrl}/users`);
  }
}
```

---

## 18.3 Deployment Options

### Static Hosting (Netlify, Vercel, Firebase, GitHub Pages)

```bash
# Build
ng build --configuration production

# The dist/my-app/ folder contains static files
# Upload to any static host
```

### Firebase Hosting
```bash
npm install -g firebase-tools
firebase login
firebase init hosting    # Select dist/my-app as public directory
firebase deploy
```

### Docker
```dockerfile
# Dockerfile
FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build -- --configuration production

FROM nginx:alpine
COPY --from=build /app/dist/my-app/browser /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

```nginx
# nginx.conf — Handle SPA routing
server {
    listen 80;
    location / {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
    }
}
```

**Important:** All SPA hosting needs the `try_files` fallback to `index.html` for client-side routing to work.

---

## 18.4 Best Practices

### Project Structure
```
src/app/
├── core/                    # Singleton services, guards, interceptors
│   ├── services/
│   ├── guards/
│   └── interceptors/
├── shared/                  # Reusable components, pipes, directives
│   ├── components/
│   ├── pipes/
│   └── directives/
├── features/                # Feature modules/routes
│   ├── auth/
│   ├── dashboard/
│   └── products/
├── models/                  # TypeScript interfaces/types
├── app.component.ts
├── app.config.ts
└── app.routes.ts
```

### Component Best Practices

```typescript
// ✅ DO: Use OnPush change detection for better performance
@Component({
  changeDetection: ChangeDetectionStrategy.OnPush,
  // ...
})

// ✅ DO: Use trackBy in loops (or track in @for)
@for (item of items; track item.id) { ... }

// ✅ DO: Unsubscribe from observables
// Use: | async pipe, takeUntilDestroyed(), or manual unsubscribe

// ✅ DO: Use signals for component state
count = signal(0);

// ✅ DO: Use inject() over constructor injection
private service = inject(MyService);

// ❌ DON'T: Put heavy logic in templates
// Bad: {{ getFilteredSortedItems() }}  — runs every CD cycle
// Good: Use computed signals or pipe the data once

// ❌ DON'T: Subscribe in components without cleaning up
// Bad: this.service.getData().subscribe(...)  // memory leak!
// Good: Use | async pipe or takeUntilDestroyed
```

### Performance Tips

```typescript
// 1. OnPush Change Detection
@Component({
  changeDetection: ChangeDetectionStrategy.OnPush
})
// Only re-renders when @Input references change or events fire

// 2. Lazy load routes (Chapter 15)
loadComponent: () => import('./heavy.component').then(m => m.HeavyComponent)

// 3. Use trackBy / track in loops
@for (item of items; track item.id) { ... }

// 4. Use pure pipes over method calls in templates
// Method: {{ transform(data) }}  ← Called every CD cycle
// Pipe: {{ data | transform }}   ← Only called when data changes

// 5. Avoid unnecessary subscriptions
// Use | async pipe instead of manual subscribe

// 6. Use Signals for reactive state
// Signals provide fine-grained reactivity
```

### Security Best Practices

```typescript
// 1. Angular auto-sanitizes HTML bindings — DON'T bypass it unless necessary
// Safe: {{ userInput }}  — auto-escaped
// Risky: [innerHTML]="userInput"  — sanitized but be cautious

// 2. Use HttpClient — it sets proper headers and handles XSRF

// 3. Never store sensitive data in localStorage
// Store JWT in httpOnly cookies when possible

// 4. Use environment files for API keys
// Never commit secrets to git

// 5. Content Security Policy headers on your server
```

---

## 18.5 Angular CLI Configuration — `angular.json`

Key settings in `angular.json`:

```json
{
  "projects": {
    "my-app": {
      "architect": {
        "build": {
          "options": {
            "outputPath": "dist/my-app",
            "budgets": [
              {
                "type": "initial",
                "maximumWarning": "500kB",
                "maximumError": "1MB"
              }
            ]
          }
        }
      }
    }
  }
}
```

**Bundle budgets** warn you if your app gets too large — great for keeping performance in check.

---

## 18.6 Essential Angular Patterns Cheat Sheet

```typescript
// 1. Smart/Dumb Component Pattern
// Smart (Container): Fetches data, manages state
// Dumb (Presentational): Receives @Input, emits @Output, displays data

// 2. Service with Signal Store Pattern
@Injectable({ providedIn: 'root' })
export class TodoStore {
  private todos = signal<Todo[]>([]);
  filteredTodos = computed(() => /* ... */);
  addTodo(title: string) { this.todos.update(t => [...t, newTodo]); }
}

// 3. Resolver Pattern — Load data before route activates
export const userResolver: ResolveFn<User> = (route) => {
  return inject(UserService).getUserById(+route.params['id']);
};
// Route: { path: 'users/:id', component: UserDetail, resolve: { user: userResolver } }

// 4. Error Handling Pattern
// Global error handler
@Injectable()
export class GlobalErrorHandler implements ErrorHandler {
  handleError(error: any): void {
    console.error('Global error:', error);
    // Send to error tracking service
  }
}

// 5. Destroy Pattern (Modern)
private destroyRef = inject(DestroyRef);
someObservable$.pipe(takeUntilDestroyed(this.destroyRef)).subscribe();
```

---

## 18.7 What's Next?

Congratulations! You now have a solid Angular foundation. Here's where to go deeper:

1. **Build a full project** — CRUD app with auth, routing, forms, and API integration
2. **Angular Material** — Google's component library for Angular (`ng add @angular/material`)
3. **Angular CDK** — Low-level UI primitives (drag-drop, virtual scrolling, overlays)
4. **Server-Side Rendering** — Angular Universal / Angular SSR
5. **Angular Signals** — Deep dive into the reactive primitives
6. **NgRx** — For complex state management needs
7. **Nx Monorepos** — For large-scale multi-app workspaces

### Recommended Resources
- Angular official docs: angular.dev
- Angular Blog: blog.angular.dev
- Angular YouTube channel
- NgRx docs: ngrx.io

---

## Final Summary — React to Angular Mapping

| React | Angular | Notes |
|-------|---------|-------|
| `function Component()` | `@Component class` | Functions vs Classes |
| JSX | HTML templates | `{x}` vs `{{x}}` |
| `useState` | `signal()` or class property | Direct mutation in Angular |
| `useEffect` | `ngOnInit` / `effect()` | Lifecycle hooks |
| `useMemo` | `computed()` | Auto-tracked in Angular |
| `useRef` | `@ViewChild` / `#ref` | Template references |
| `useContext` | Services + DI | No Provider wrappers |
| Props | `@Input()` | Decorator syntax |
| Callback props | `@Output() EventEmitter` | Events instead of callbacks |
| `children` | `<ng-content>` | Content projection |
| React Router | Angular Router | Built-in |
| Axios/fetch | HttpClient | Built-in, returns Observables |
| Redux | NgRx or Signal Stores | Same concepts |
| CSS Modules | Scoped styles | Built-in, automatic |
| `React.lazy` | `loadComponent` | Route-based lazy loading |
| Jest/Vitest | Jasmine/Karma/Jest | Built-in test setup |

---

You've completed the Angular Mastery Course! Time to build something awesome. 🎉
