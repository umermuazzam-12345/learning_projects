# Chapter 17: Testing

Angular has testing built-in — Jasmine (test framework) + Karma (test runner) come pre-configured. Angular also supports Jest.

---

## 17.1 Testing Setup

```bash
# Run all tests
ng test

# Run tests with code coverage
ng test --code-coverage

# Run tests once (CI mode)
ng test --watch=false
```

Angular tests use:
- **Jasmine** — `describe`, `it`, `expect` (like Jest)
- **TestBed** — Angular's testing utility for configuring components/services in tests
- **Karma** — Test runner (or Jest as alternative)

---

## 17.2 Testing a Service

### Angular
```typescript
// calculator.service.ts
@Injectable({ providedIn: 'root' })
export class CalculatorService {
  add(a: number, b: number): number { return a + b; }
  subtract(a: number, b: number): number { return a - b; }
  multiply(a: number, b: number): number { return a * b; }
  divide(a: number, b: number): number {
    if (b === 0) throw new Error('Cannot divide by zero');
    return a / b;
  }
}
```

```typescript
// calculator.service.spec.ts
import { TestBed } from '@angular/core/testing';
import { CalculatorService } from './calculator.service';

describe('CalculatorService', () => {
  let service: CalculatorService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(CalculatorService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should add two numbers', () => {
    expect(service.add(2, 3)).toBe(5);
    expect(service.add(-1, 1)).toBe(0);
  });

  it('should subtract two numbers', () => {
    expect(service.subtract(5, 3)).toBe(2);
  });

  it('should multiply two numbers', () => {
    expect(service.multiply(4, 5)).toBe(20);
  });

  it('should divide two numbers', () => {
    expect(service.divide(10, 2)).toBe(5);
  });

  it('should throw error when dividing by zero', () => {
    expect(() => service.divide(10, 0)).toThrowError('Cannot divide by zero');
  });
});
```

### React Equivalent (Jest)
```tsx
// Same test logic, different setup
import { CalculatorService } from './calculator.service';

describe('CalculatorService', () => {
  const service = new CalculatorService();

  test('adds two numbers', () => {
    expect(service.add(2, 3)).toBe(5);
  });
});
```

**Key Difference:** Angular uses `TestBed.inject()` to get service instances (respecting DI). React tests just instantiate directly or mock.

---

## 17.3 Testing a Component

### Angular
```typescript
// greeting.component.ts
@Component({
  selector: 'app-greeting',
  standalone: true,
  template: `
    <h1>Hello, {{ name }}!</h1>
    <button (click)="changeName()">Change Name</button>
  `
})
export class GreetingComponent {
  @Input() name: string = 'World';

  changeName(): void {
    this.name = 'Angular';
  }
}
```

```typescript
// greeting.component.spec.ts
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { GreetingComponent } from './greeting.component';

describe('GreetingComponent', () => {
  let component: GreetingComponent;
  let fixture: ComponentFixture<GreetingComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [GreetingComponent]    // Standalone components go in imports
    }).compileComponents();

    fixture = TestBed.createComponent(GreetingComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();    // Trigger initial change detection
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should display default name', () => {
    const element: HTMLElement = fixture.nativeElement;
    expect(element.querySelector('h1')?.textContent).toContain('Hello, World!');
  });

  it('should display input name', () => {
    component.name = 'Developer';
    fixture.detectChanges();    // Must trigger CD after changing data
    const element: HTMLElement = fixture.nativeElement;
    expect(element.querySelector('h1')?.textContent).toContain('Hello, Developer!');
  });

  it('should change name on button click', () => {
    const button = fixture.nativeElement.querySelector('button');
    button.click();
    fixture.detectChanges();
    expect(component.name).toBe('Angular');
    expect(fixture.nativeElement.querySelector('h1')?.textContent).toContain('Hello, Angular!');
  });
});
```

### React Equivalent (React Testing Library)
```tsx
import { render, screen, fireEvent } from '@testing-library/react';

test('displays default name', () => {
  render(<Greeting />);
  expect(screen.getByText(/Hello, World!/)).toBeInTheDocument();
});

test('changes name on button click', () => {
  render(<Greeting />);
  fireEvent.click(screen.getByText('Change Name'));
  expect(screen.getByText(/Hello, Angular!/)).toBeInTheDocument();
});
```

---

## 17.4 Testing Services with HTTP

```typescript
// user.service.spec.ts
import { TestBed } from '@angular/core/testing';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideHttpClient } from '@angular/common/http';
import { UserService } from './user.service';

describe('UserService', () => {
  let service: UserService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting()
      ]
    });
    service = TestBed.inject(UserService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();    // Ensure no unexpected requests
  });

  it('should fetch users', () => {
    const mockUsers = [
      { id: 1, name: 'Alice', email: 'alice@test.com' },
      { id: 2, name: 'Bob', email: 'bob@test.com' }
    ];

    service.getUsers().subscribe(users => {
      expect(users.length).toBe(2);
      expect(users[0].name).toBe('Alice');
    });

    // Expect a GET request and respond with mock data
    const req = httpMock.expectOne('https://jsonplaceholder.typicode.com/users');
    expect(req.request.method).toBe('GET');
    req.flush(mockUsers);
  });

  it('should handle error', () => {
    service.getUsers().subscribe({
      next: () => fail('should have failed'),
      error: (error) => {
        expect(error.status).toBe(500);
      }
    });

    const req = httpMock.expectOne('https://jsonplaceholder.typicode.com/users');
    req.flush('Server Error', { status: 500, statusText: 'Internal Server Error' });
  });
});
```

---

## 17.5 Testing with Mocked Dependencies

```typescript
// component that depends on a service
describe('UserListComponent', () => {
  let component: UserListComponent;
  let fixture: ComponentFixture<UserListComponent>;
  let mockUserService: jasmine.SpyObj<UserService>;

  beforeEach(async () => {
    // Create a mock service
    mockUserService = jasmine.createSpyObj('UserService', ['getUsers', 'deleteUser']);
    mockUserService.getUsers.and.returnValue(of([
      { id: 1, name: 'Alice', email: 'alice@test.com' }
    ]));

    await TestBed.configureTestingModule({
      imports: [UserListComponent],
      providers: [
        { provide: UserService, useValue: mockUserService }  // Inject mock
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(UserListComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should load users on init', () => {
    expect(mockUserService.getUsers).toHaveBeenCalled();
    expect(component.users.length).toBe(1);
  });

  it('should display user names', () => {
    const element = fixture.nativeElement;
    expect(element.textContent).toContain('Alice');
  });

  it('should call deleteUser when delete clicked', () => {
    mockUserService.deleteUser.and.returnValue(of(void 0));
    component.deleteUser(1);
    expect(mockUserService.deleteUser).toHaveBeenCalledWith(1);
  });
});
```

---

## 17.6 Common Testing Patterns

```typescript
// Test async operations
it('should load data asynchronously', fakeAsync(() => {
  component.loadData();
  tick(1000);              // Simulate time passage
  fixture.detectChanges();
  expect(component.data).toBeTruthy();
}));

// Test with waitForAsync
it('should work with promises', waitForAsync(() => {
  component.loadData().then(() => {
    fixture.detectChanges();
    expect(component.data).toBeTruthy();
  });
}));

// Test form validity
it('should be invalid when empty', () => {
  expect(component.form.valid).toBeFalsy();
  component.form.patchValue({ name: 'John', email: 'john@test.com' });
  expect(component.form.valid).toBeTruthy();
});
```

---

## Summary

| Concept | Angular Testing | React Testing |
|---------|----------------|---------------|
| Framework | Jasmine + Karma | Jest + RTL |
| Component setup | `TestBed.configureTestingModule` | `render(<Component />)` |
| Get element | `fixture.nativeElement.querySelector` | `screen.getByText()` |
| Trigger CD | `fixture.detectChanges()` | Automatic |
| Mock service | `jasmine.createSpyObj` + DI | `jest.mock()` |
| HTTP mocking | `HttpTestingController` | `msw` or `jest.mock` |
| Run tests | `ng test` | `npm test` |

---

## Exercise

1. Write tests for a `CounterComponent` (increment, decrement, reset)
2. Test a service that makes HTTP calls using `HttpTestingController`
3. Test a form component — valid/invalid states and submission

**Next Chapter:** [Deployment & Best Practices →](18-deployment-and-best-practices.md)
