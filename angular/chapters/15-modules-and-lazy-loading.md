# Chapter 15: Modules & Lazy Loading

Angular's module system organizes your app into cohesive blocks. Modern Angular (v17+) favors **standalone components**, but understanding NgModules is important for existing codebases.

---

## 15.1 Standalone Components vs NgModules

```
Modern Angular (v17+)        Legacy Angular
─────────────────────        ─────────────
Standalone Components        NgModules
No module files needed       Every component belongs to a module
imports: [] in @Component    declarations: [] in @NgModule
Simpler, less boilerplate    More structure, more files
This is the future           Still works, widely used
```

### Standalone Component (Modern — what you've been using)
```typescript
@Component({
  selector: 'app-hello',
  standalone: true,          // ← Key flag
  imports: [CommonModule],   // ← Import what you need directly
  template: `<h1>Hello!</h1>`
})
export class HelloComponent {}
```

### NgModule-based Component (Legacy)
```typescript
// hello.component.ts
@Component({
  selector: 'app-hello',
  // No standalone flag
  template: `<h1>Hello!</h1>`
})
export class HelloComponent {}

// hello.module.ts (required!)
@NgModule({
  declarations: [HelloComponent],    // Register component
  imports: [CommonModule],           // Import dependencies
  exports: [HelloComponent]          // Make available to other modules
})
export class HelloModule {}
```

---

## 15.2 Feature Modules (Organizing Large Apps)

Even with standalone components, you organize features by folder. With NgModules, you also had module files:

### Modern Approach (Standalone + Route Files)
```
src/app/
├── features/
│   ├── dashboard/
│   │   ├── dashboard.component.ts
│   │   ├── dashboard.routes.ts        ← Route config
│   │   ├── widgets/
│   │   │   ├── chart.component.ts
│   │   │   └── stats.component.ts
│   │   └── services/
│   │       └── dashboard.service.ts
│   ├── auth/
│   │   ├── login.component.ts
│   │   ├── register.component.ts
│   │   ├── auth.routes.ts
│   │   └── services/
│   │       └── auth.service.ts
│   └── products/
│       ├── product-list.component.ts
│       ├── product-detail.component.ts
│       ├── products.routes.ts
│       └── services/
│           └── product.service.ts
├── shared/
│   ├── components/
│   │   ├── header.component.ts
│   │   └── footer.component.ts
│   ├── pipes/
│   │   └── truncate.pipe.ts
│   └── directives/
│       └── highlight.directive.ts
├── app.component.ts
├── app.config.ts
└── app.routes.ts
```

---

## 15.3 Lazy Loading — Load Features On Demand

Lazy loading splits your app into chunks that load only when needed. This dramatically improves initial load time.

### Angular — Lazy Loading Routes
```typescript
// app.routes.ts
export const routes: Routes = [
  { path: '', component: HomeComponent },

  // Lazy load single component
  {
    path: 'about',
    loadComponent: () =>
      import('./pages/about/about.component').then(m => m.AboutComponent)
  },

  // Lazy load a group of routes
  {
    path: 'dashboard',
    loadChildren: () =>
      import('./features/dashboard/dashboard.routes').then(m => m.DASHBOARD_ROUTES)
  },

  {
    path: 'products',
    loadChildren: () =>
      import('./features/products/products.routes').then(m => m.PRODUCT_ROUTES)
  },

  {
    path: 'admin',
    loadChildren: () =>
      import('./features/admin/admin.routes').then(m => m.ADMIN_ROUTES),
    canActivate: [authGuard, adminGuard]
  }
];
```

```typescript
// features/dashboard/dashboard.routes.ts
import { Routes } from '@angular/router';

export const DASHBOARD_ROUTES: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./dashboard.component').then(m => m.DashboardComponent),
    children: [
      {
        path: '',
        loadComponent: () =>
          import('./overview/overview.component').then(m => m.OverviewComponent)
      },
      {
        path: 'analytics',
        loadComponent: () =>
          import('./analytics/analytics.component').then(m => m.AnalyticsComponent)
      }
    ]
  }
];
```

### React Equivalent
```tsx
const Dashboard = lazy(() => import('./features/dashboard/Dashboard'));
const Products = lazy(() => import('./features/products/Products'));
const Admin = lazy(() => import('./features/admin/Admin'));

function App() {
  return (
    <Suspense fallback={<Loading />}>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/dashboard/*" element={<Dashboard />} />
        <Route path="/products/*" element={<Products />} />
        <Route path="/admin/*" element={<Admin />} />
      </Routes>
    </Suspense>
  );
}
```

---

## 15.4 Preloading Strategies

Angular lets you control when lazy chunks load:

```typescript
// app.config.ts
import { provideRouter, withPreloading, PreloadAllModules } from '@angular/router';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(
      routes,
      withPreloading(PreloadAllModules)  // Preload all lazy routes after initial load
    )
  ]
};
```

| Strategy | Behavior |
|----------|----------|
| No preloading (default) | Load only when user navigates |
| `PreloadAllModules` | Load all lazy routes in background after initial load |
| Custom preloading | Choose which routes to preload |

---

## 15.5 Shared Module / Shared Exports

With standalone components, sharing is simple — just export and import directly:

```typescript
// shared/components/button.component.ts
@Component({
  selector: 'app-button',
  standalone: true,
  template: `
    <button [class]="variant" [disabled]="disabled">
      <ng-content />
    </button>
  `
})
export class ButtonComponent {
  @Input() variant: 'primary' | 'secondary' | 'danger' = 'primary';
  @Input() disabled = false;
}

// Use anywhere:
import { ButtonComponent } from '../../shared/components/button.component';

@Component({
  imports: [ButtonComponent],
  template: `<app-button variant="primary">Click me</app-button>`
})
```

---

## Summary

| Concept | Angular | React |
|---------|---------|-------|
| Code organization | Standalone components + folders | Components + folders |
| Lazy loading | `loadComponent` / `loadChildren` | `React.lazy()` |
| Loading UI | Router events (manual) | `<Suspense fallback>` |
| Preloading | `PreloadAllModules` | No built-in equivalent |
| Shared code | Direct imports | Direct imports |

---

## Exercise

1. Refactor a multi-page app to lazy load each feature section
2. Add a loading indicator that shows during lazy load
3. Implement a custom preloading strategy that only preloads routes the user is likely to visit

**Next Chapter:** [Authentication & Route Guards →](16-authentication-and-guards.md)
