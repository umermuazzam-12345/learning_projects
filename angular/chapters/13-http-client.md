# Chapter 13: HTTP Client

Angular has a built-in HTTP client — no Axios needed! It returns Observables, integrates with RxJS, and supports interceptors for auth, logging, and error handling.

---

## 13.1 Setup

```typescript
// app.config.ts
import { ApplicationConfig } from '@angular/core';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { provideRouter } from '@angular/router';
import { routes } from './app.routes';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient()    // ← Enable HttpClient
  ]
};
```

---

## 13.2 Basic HTTP Requests

### Angular — Service
```typescript
// user.service.ts
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

interface User {
  id: number;
  name: string;
  email: string;
}

@Injectable({ providedIn: 'root' })
export class UserService {
  private http = inject(HttpClient);
  private apiUrl = 'https://jsonplaceholder.typicode.com/users';

  // GET — fetch all users
  getUsers(): Observable<User[]> {
    return this.http.get<User[]>(this.apiUrl);
  }

  // GET — fetch single user
  getUserById(id: number): Observable<User> {
    return this.http.get<User>(`${this.apiUrl}/${id}`);
  }

  // POST — create user
  createUser(user: Partial<User>): Observable<User> {
    return this.http.post<User>(this.apiUrl, user);
  }

  // PUT — update user (full replace)
  updateUser(id: number, user: User): Observable<User> {
    return this.http.put<User>(`${this.apiUrl}/${id}`, user);
  }

  // PATCH — partial update
  patchUser(id: number, updates: Partial<User>): Observable<User> {
    return this.http.patch<User>(`${this.apiUrl}/${id}`, updates);
  }

  // DELETE
  deleteUser(id: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${id}`);
  }
}
```

### Using in a Component
```typescript
import { Component, OnInit, inject } from '@angular/core';
import { AsyncPipe } from '@angular/common';
import { UserService } from '../services/user.service';
import { Observable } from 'rxjs';

@Component({
  selector: 'app-user-list',
  standalone: true,
  imports: [AsyncPipe],
  template: `
    @if (users$ | async; as users) {
      @for (user of users; track user.id) {
        <div class="user-card">
          <h3>{{ user.name }}</h3>
          <p>{{ user.email }}</p>
          <button (click)="deleteUser(user.id)">Delete</button>
        </div>
      }
    } @else {
      <p>Loading users...</p>
    }
  `
})
export class UserListComponent implements OnInit {
  private userService = inject(UserService);
  users$!: Observable<any[]>;

  ngOnInit(): void {
    this.loadUsers();
  }

  loadUsers(): void {
    this.users$ = this.userService.getUsers();
  }

  deleteUser(id: number): void {
    this.userService.deleteUser(id).subscribe(() => {
      this.loadUsers();  // Refresh list
    });
  }
}
```

### React Equivalent
```tsx
// React — using fetch or axios
function UserList() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('https://jsonplaceholder.typicode.com/users')
      .then(res => res.json())
      .then(data => { setUsers(data); setLoading(false); });
  }, []);

  const deleteUser = async (id: number) => {
    await fetch(`/api/users/${id}`, { method: 'DELETE' });
    setUsers(users.filter(u => u.id !== id));
  };

  if (loading) return <p>Loading...</p>;
  return users.map(user => (
    <div key={user.id}>
      <h3>{user.name}</h3>
      <button onClick={() => deleteUser(user.id)}>Delete</button>
    </div>
  ));
}
```

**Key Differences:**
- Angular returns `Observable` — lazy (no request until subscribed)
- React uses `Promise` — eager (fires immediately)
- Angular: `| async` pipe handles subscribe/unsubscribe automatically
- React: Manual `useState` + `useEffect`

---

## 13.3 Request Options

```typescript
// Headers
this.http.get<User[]>(this.apiUrl, {
  headers: {
    'Authorization': 'Bearer my-token',
    'Content-Type': 'application/json'
  }
});

// Query parameters
this.http.get<User[]>(this.apiUrl, {
  params: {
    page: '1',
    limit: '10',
    sort: 'name'
  }
});
// URL becomes: /api/users?page=1&limit=10&sort=name

// Observe full response (not just body)
this.http.get<User[]>(this.apiUrl, {
  observe: 'response'
}).subscribe(response => {
  console.log('Status:', response.status);
  console.log('Headers:', response.headers);
  console.log('Body:', response.body);
});

// Get response as text
this.http.get(this.apiUrl, { responseType: 'text' });

// Get response as blob (for file downloads)
this.http.get(this.apiUrl, { responseType: 'blob' });
```

---

## 13.4 Error Handling

### Angular
```typescript
import { catchError, retry } from 'rxjs/operators';
import { of, throwError } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class UserService {
  private http = inject(HttpClient);

  getUsers(): Observable<User[]> {
    return this.http.get<User[]>(this.apiUrl).pipe(
      retry(2),   // Retry failed request up to 2 times
      catchError(error => {
        console.error('HTTP Error:', error);

        if (error.status === 404) {
          console.error('Not found');
          return of([]);  // Return empty array as fallback
        }

        if (error.status === 401) {
          // Redirect to login
          this.router.navigate(['/login']);
        }

        if (error.status === 0) {
          console.error('Network error — are you offline?');
        }

        // Re-throw for the component to handle
        return throwError(() => new Error('Something went wrong'));
      })
    );
  }
}
```

### Component Error Handling
```typescript
@Component({
  template: `
    @if (error) {
      <div class="error-banner">
        {{ error }}
        <button (click)="loadUsers()">Retry</button>
      </div>
    }

    @if (loading) {
      <p>Loading...</p>
    }

    @for (user of users; track user.id) {
      <div>{{ user.name }}</div>
    }
  `
})
export class UserListComponent {
  users: User[] = [];
  loading = false;
  error = '';

  private userService = inject(UserService);

  ngOnInit() { this.loadUsers(); }

  loadUsers(): void {
    this.loading = true;
    this.error = '';
    this.userService.getUsers().subscribe({
      next: (users) => {
        this.users = users;
        this.loading = false;
      },
      error: (err) => {
        this.error = err.message;
        this.loading = false;
      }
    });
  }
}
```

---

## 13.5 HTTP Interceptors

Interceptors are middleware for HTTP requests/responses. They can modify requests, add auth tokens, handle errors globally, add logging, etc.

### Angular — Auth Interceptor
```typescript
// auth.interceptor.ts
import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { AuthService } from '../services/auth.service';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const authService = inject(AuthService);
  const token = authService.getToken();

  if (token) {
    // Clone request and add Authorization header
    const authReq = req.clone({
      setHeaders: {
        Authorization: `Bearer ${token}`
      }
    });
    return next(authReq);
  }

  return next(req);
};
```

### Logging Interceptor
```typescript
// logging.interceptor.ts
import { HttpInterceptorFn } from '@angular/common/http';
import { tap } from 'rxjs/operators';

export const loggingInterceptor: HttpInterceptorFn = (req, next) => {
  const started = Date.now();
  console.log(`→ ${req.method} ${req.url}`);

  return next(req).pipe(
    tap({
      next: (event) => {
        if (event.type !== 0) {  // Skip initial event
          const elapsed = Date.now() - started;
          console.log(`← ${req.method} ${req.url} (${elapsed}ms)`);
        }
      },
      error: (error) => {
        const elapsed = Date.now() - started;
        console.error(`✗ ${req.method} ${req.url} failed (${elapsed}ms):`, error.status);
      }
    })
  );
};
```

### Register Interceptors
```typescript
// app.config.ts
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { authInterceptor } from './interceptors/auth.interceptor';
import { loggingInterceptor } from './interceptors/logging.interceptor';

export const appConfig: ApplicationConfig = {
  providers: [
    provideHttpClient(
      withInterceptors([
        authInterceptor,
        loggingInterceptor
      ])
    )
  ]
};
```

### React Equivalent (Axios Interceptors)
```tsx
// React — using Axios interceptors
const api = axios.create({ baseURL: '/api' });

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

---

## 13.6 Complete CRUD Example

```typescript
// todo.service.ts
@Injectable({ providedIn: 'root' })
export class TodoService {
  private http = inject(HttpClient);
  private apiUrl = 'https://jsonplaceholder.typicode.com/todos';

  getTodos(limit = 10): Observable<Todo[]> {
    return this.http.get<Todo[]>(this.apiUrl, {
      params: { _limit: limit.toString() }
    });
  }

  addTodo(title: string): Observable<Todo> {
    return this.http.post<Todo>(this.apiUrl, {
      title,
      completed: false,
      userId: 1
    });
  }

  toggleTodo(todo: Todo): Observable<Todo> {
    return this.http.patch<Todo>(`${this.apiUrl}/${todo.id}`, {
      completed: !todo.completed
    });
  }

  deleteTodo(id: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${id}`);
  }
}
```

```typescript
// todo-list.component.ts
@Component({
  selector: 'app-todo-list',
  standalone: true,
  imports: [FormsModule],
  template: `
    <h2>Todos</h2>

    <div class="add-todo">
      <input [(ngModel)]="newTitle" placeholder="New todo..."
             (keyup.enter)="addTodo()">
      <button (click)="addTodo()" [disabled]="!newTitle.trim()">Add</button>
    </div>

    @if (loading) {
      <p>Loading...</p>
    }

    @for (todo of todos; track todo.id) {
      <div class="todo-item" [class.completed]="todo.completed">
        <input type="checkbox" [checked]="todo.completed"
               (change)="toggleTodo(todo)">
        <span>{{ todo.title }}</span>
        <button (click)="deleteTodo(todo.id)">×</button>
      </div>
    }
  `
})
export class TodoListComponent implements OnInit {
  private todoService = inject(TodoService);

  todos: Todo[] = [];
  newTitle = '';
  loading = false;

  ngOnInit(): void {
    this.loading = true;
    this.todoService.getTodos(20).subscribe(todos => {
      this.todos = todos;
      this.loading = false;
    });
  }

  addTodo(): void {
    if (!this.newTitle.trim()) return;
    this.todoService.addTodo(this.newTitle).subscribe(todo => {
      this.todos.unshift(todo);
      this.newTitle = '';
    });
  }

  toggleTodo(todo: Todo): void {
    this.todoService.toggleTodo(todo).subscribe(updated => {
      todo.completed = updated.completed;
    });
  }

  deleteTodo(id: number): void {
    this.todoService.deleteTodo(id).subscribe(() => {
      this.todos = this.todos.filter(t => t.id !== id);
    });
  }
}
```

---

## Summary

| Concept | Angular HttpClient | React (fetch/axios) |
|---------|-------------------|-------------------|
| Import | `provideHttpClient()` | `npm install axios` |
| GET | `http.get<T>(url)` → Observable | `fetch(url)` → Promise |
| POST | `http.post<T>(url, body)` | `fetch(url, { method: 'POST' })` |
| Auto JSON | Yes (built-in) | Manual `res.json()` |
| Interceptors | `HttpInterceptorFn` (built-in) | Axios interceptors |
| Error handling | `catchError` operator | `.catch()` / try-catch |
| Cancel request | Unsubscribe from Observable | AbortController |
| Retry | `retry(n)` operator | Manual retry logic |
| Type safety | Generic `get<User[]>()` | Manual type assertion |

---

## Exercise

1. Build a "GitHub User Search" that calls the GitHub API and displays user profiles
2. Create an interceptor that shows a loading spinner for every HTTP request
3. Build a CRUD interface for posts using JSONPlaceholder API

**Next Chapter:** [State Management →](14-state-management.md)
