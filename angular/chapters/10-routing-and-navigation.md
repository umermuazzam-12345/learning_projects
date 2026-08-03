# Chapter 10: Routing & Navigation

Angular has a powerful built-in router — no need for `react-router-dom`. It's configured differently but achieves the same results.

---

## 10.1 Setting Up Routes

### Angular
```typescript
// app.routes.ts
import { Routes } from '@angular/router';
import { HomeComponent } from './pages/home/home.component';
import { AboutComponent } from './pages/about/about.component';
import { ContactComponent } from './pages/contact/contact.component';
import { NotFoundComponent } from './pages/not-found/not-found.component';

export const routes: Routes = [
  { path: '', component: HomeComponent },                // "/" route
  { path: 'about', component: AboutComponent },          // "/about"
  { path: 'contact', component: ContactComponent },      // "/contact"
  { path: '**', component: NotFoundComponent },          // 404 catch-all (must be last!)
];
```

```typescript
// app.config.ts
import { ApplicationConfig } from '@angular/core';
import { provideRouter } from '@angular/router';
import { routes } from './app.routes';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes)
  ]
};
```

```typescript
// app.component.ts
import { Component } from '@angular/core';
import { RouterOutlet, RouterLink, RouterLinkActive } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <nav>
      <!-- routerLink = React's <Link to=""> -->
      <a routerLink="/" routerLinkActive="active"
         [routerLinkActiveOptions]="{ exact: true }">Home</a>
      <a routerLink="/about" routerLinkActive="active">About</a>
      <a routerLink="/contact" routerLinkActive="active">Contact</a>
    </nav>

    <!-- router-outlet = React's <Outlet /> -->
    <router-outlet />
  `,
  styles: [`
    nav a { margin: 0 10px; text-decoration: none; }
    nav a.active { font-weight: bold; color: #007bff; }
  `]
})
export class AppComponent {}
```

### React Equivalent
```tsx
// React Router
import { BrowserRouter, Routes, Route, Link, NavLink, Outlet } from 'react-router-dom';

function App() {
  return (
    <BrowserRouter>
      <nav>
        <NavLink to="/" className={({isActive}) => isActive ? 'active' : ''}>Home</NavLink>
        <NavLink to="/about">About</NavLink>
        <NavLink to="/contact">Contact</NavLink>
      </nav>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/about" element={<About />} />
        <Route path="/contact" element={<Contact />} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </BrowserRouter>
  );
}
```

**Comparison:**
- Angular: `routerLink="/about"` = React: `<Link to="/about">`
- Angular: `<router-outlet />` = React: `<Outlet />`
- Angular: `routerLinkActive="active"` = React: `NavLink` with `className`

---

## 10.2 Route Parameters

### Angular
```typescript
// app.routes.ts
export const routes: Routes = [
  { path: 'users', component: UserListComponent },
  { path: 'users/:id', component: UserDetailComponent },    // :id = dynamic param
  { path: 'posts/:postId/comments/:commentId', component: CommentComponent },
];
```

```typescript
// user-detail.component.ts
import { Component, OnInit, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';

@Component({
  selector: 'app-user-detail',
  standalone: true,
  template: `
    <h2>User ID: {{ userId }}</h2>
  `
})
export class UserDetailComponent implements OnInit {
  userId: string = '';
  private route = inject(ActivatedRoute);

  ngOnInit(): void {
    // Snapshot — gets value once
    this.userId = this.route.snapshot.params['id'];

    // Or reactive — updates when param changes (better for same-route navigation)
    this.route.params.subscribe(params => {
      this.userId = params['id'];
      // Reload data for new user
    });
  }
}
```

### React Equivalent
```tsx
import { useParams } from 'react-router-dom';

function UserDetail() {
  const { id } = useParams();
  return <h2>User ID: {id}</h2>;
}
```

---

## 10.3 Query Parameters

### Angular
```typescript
// Navigate with query params
// URL: /products?category=electronics&sort=price

@Component({
  selector: 'app-product-list',
  standalone: true,
  imports: [RouterLink],
  template: `
    <!-- Set query params in template -->
    <a [routerLink]="['/products']"
       [queryParams]="{ category: 'electronics', sort: 'price' }">
      Electronics
    </a>

    <p>Category: {{ category }}</p>
    <p>Sort: {{ sort }}</p>
  `
})
export class ProductListComponent implements OnInit {
  category: string = '';
  sort: string = '';
  private route = inject(ActivatedRoute);

  ngOnInit(): void {
    this.route.queryParams.subscribe(params => {
      this.category = params['category'] || 'all';
      this.sort = params['sort'] || 'name';
    });
  }
}
```

### React Equivalent
```tsx
import { useSearchParams } from 'react-router-dom';

function ProductList() {
  const [searchParams] = useSearchParams();
  const category = searchParams.get('category') || 'all';
  const sort = searchParams.get('sort') || 'name';
  return <p>Category: {category}, Sort: {sort}</p>;
}
```

---

## 10.4 Programmatic Navigation

### Angular
```typescript
import { Router } from '@angular/router';

@Component({
  selector: 'app-login',
  standalone: true,
  template: `<button (click)="onLogin()">Login</button>`
})
export class LoginComponent {
  private router = inject(Router);

  onLogin(): void {
    // Simulate login...
    // Navigate programmatically
    this.router.navigate(['/dashboard']);

    // With route params
    this.router.navigate(['/users', 123]);  // → /users/123

    // With query params
    this.router.navigate(['/products'], {
      queryParams: { category: 'books', page: 1 }
    });  // → /products?category=books&page=1

    // Relative navigation
    this.router.navigate(['../sibling'], { relativeTo: this.route });
  }
}
```

### React Equivalent
```tsx
import { useNavigate } from 'react-router-dom';

function Login() {
  const navigate = useNavigate();

  const onLogin = () => {
    navigate('/dashboard');
    navigate(`/users/123`);
    navigate('/products?category=books&page=1');
  };

  return <button onClick={onLogin}>Login</button>;
}
```

---

## 10.5 Nested Routes (Child Routes)

### Angular
```typescript
// app.routes.ts
export const routes: Routes = [
  {
    path: 'dashboard',
    component: DashboardComponent,
    children: [
      { path: '', component: DashboardOverviewComponent },      // /dashboard
      { path: 'analytics', component: AnalyticsComponent },     // /dashboard/analytics
      { path: 'settings', component: SettingsComponent },       // /dashboard/settings
      {
        path: 'users',
        component: UsersComponent,
        children: [
          { path: '', component: UserListComponent },           // /dashboard/users
          { path: ':id', component: UserDetailComponent },      // /dashboard/users/123
        ]
      }
    ]
  }
];
```

```typescript
// dashboard.component.ts — needs its own router-outlet for children
@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <h1>Dashboard</h1>
    <nav>
      <a routerLink="./" routerLinkActive="active"
         [routerLinkActiveOptions]="{ exact: true }">Overview</a>
      <a routerLink="analytics" routerLinkActive="active">Analytics</a>
      <a routerLink="settings" routerLinkActive="active">Settings</a>
      <a routerLink="users" routerLinkActive="active">Users</a>
    </nav>
    <router-outlet />  <!-- Child routes render here -->
  `
})
export class DashboardComponent {}
```

### React Equivalent
```tsx
<Route path="/dashboard" element={<Dashboard />}>
  <Route index element={<Overview />} />
  <Route path="analytics" element={<Analytics />} />
  <Route path="settings" element={<Settings />} />
  <Route path="users" element={<Users />}>
    <Route index element={<UserList />} />
    <Route path=":id" element={<UserDetail />} />
  </Route>
</Route>

function Dashboard() {
  return (
    <>
      <h1>Dashboard</h1>
      <nav>...</nav>
      <Outlet />  {/* Child routes render here */}
    </>
  );
}
```

---

## 10.6 Lazy Loading Routes

Load route components only when needed — huge performance win for large apps.

### Angular
```typescript
// app.routes.ts
export const routes: Routes = [
  { path: '', component: HomeComponent },
  {
    path: 'admin',
    loadComponent: () =>
      import('./pages/admin/admin.component').then(m => m.AdminComponent)
  },
  {
    path: 'dashboard',
    loadChildren: () =>
      import('./pages/dashboard/dashboard.routes').then(m => m.DASHBOARD_ROUTES)
  }
];
```

```typescript
// dashboard/dashboard.routes.ts
import { Routes } from '@angular/router';

export const DASHBOARD_ROUTES: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./dashboard.component').then(m => m.DashboardComponent),
    children: [
      { path: '', loadComponent: () => import('./overview/overview.component').then(m => m.OverviewComponent) },
      { path: 'stats', loadComponent: () => import('./stats/stats.component').then(m => m.StatsComponent) },
    ]
  }
];
```

### React Equivalent
```tsx
const Admin = lazy(() => import('./pages/Admin'));
const Dashboard = lazy(() => import('./pages/Dashboard'));

<Suspense fallback={<Loading />}>
  <Routes>
    <Route path="/admin" element={<Admin />} />
    <Route path="/dashboard/*" element={<Dashboard />} />
  </Routes>
</Suspense>
```

---

## 10.7 Route Guards

Guards protect routes — check if a user can access a route before navigation occurs.

```typescript
// auth.guard.ts
import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const authGuard: CanActivateFn = (route, state) => {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (authService.isLoggedIn()) {
    return true;
  }

  // Redirect to login with return URL
  router.navigate(['/login'], {
    queryParams: { returnUrl: state.url }
  });
  return false;
};

// Role-based guard
export const adminGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  return authService.hasRole('admin');
};
```

```typescript
// Apply guard to routes
export const routes: Routes = [
  { path: 'login', component: LoginComponent },
  {
    path: 'dashboard',
    component: DashboardComponent,
    canActivate: [authGuard],       // Must be logged in
  },
  {
    path: 'admin',
    component: AdminComponent,
    canActivate: [authGuard, adminGuard],  // Must be logged in AND admin
  },
];
```

### React Equivalent
```tsx
// React — no built-in guards, use wrapper components
function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isLoggedIn } = useAuth();
  if (!isLoggedIn) return <Navigate to="/login" />;
  return children;
}

<Route path="/dashboard" element={
  <ProtectedRoute><Dashboard /></ProtectedRoute>
} />
```

---

## Summary

| Concept | Angular | React Router |
|---------|---------|-------------|
| Define routes | `Routes` array in config | `<Route>` components |
| Links | `routerLink="/path"` | `<Link to="/path">` |
| Active class | `routerLinkActive="active"` | `NavLink` className |
| Render area | `<router-outlet />` | `<Outlet />` |
| Route params | `ActivatedRoute.params` | `useParams()` |
| Query params | `ActivatedRoute.queryParams` | `useSearchParams()` |
| Programmatic nav | `Router.navigate()` | `useNavigate()` |
| Nested routes | `children: [...]` | Nested `<Route>` |
| Lazy loading | `loadComponent: () => import()` | `React.lazy()` |
| Guards | `canActivate: [guard]` | Wrapper components |

---

## Exercise

1. Build a multi-page app with Home, About, and Contact pages
2. Add a blog section with `/blog` (list) and `/blog/:slug` (detail) routes
3. Implement an auth guard that redirects unauthenticated users to login

**Next Chapter:** [Forms — Template-Driven →](11-forms-template-driven.md)
