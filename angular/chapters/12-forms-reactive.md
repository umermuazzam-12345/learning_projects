# Chapter 12: Forms — Reactive

Reactive forms give you full control in TypeScript. They're more powerful, more testable, and better for complex forms. **This is what you'll use in production.**

---

## 12.1 Setup

```typescript
import { Component } from '@angular/core';
import { ReactiveFormsModule, FormGroup, FormControl, Validators } from '@angular/forms';

@Component({
  selector: 'app-signup',
  standalone: true,
  imports: [ReactiveFormsModule],    // Not FormsModule!
  template: `...`
})
```

---

## 12.2 Basic Reactive Form

### Angular
```typescript
import { Component } from '@angular/core';
import { ReactiveFormsModule, FormGroup, FormControl, Validators } from '@angular/forms';

@Component({
  selector: 'app-signup',
  standalone: true,
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="signupForm" (ngSubmit)="onSubmit()">
      <div class="form-group">
        <label>Name</label>
        <input formControlName="name">
        @if (signupForm.get('name')?.invalid && signupForm.get('name')?.touched) {
          <small class="error">
            @if (signupForm.get('name')?.errors?.['required']) { Name is required }
            @if (signupForm.get('name')?.errors?.['minlength']) { Min 3 characters }
          </small>
        }
      </div>

      <div class="form-group">
        <label>Email</label>
        <input formControlName="email" type="email">
        @if (signupForm.get('email')?.invalid && signupForm.get('email')?.touched) {
          <small class="error">Please enter a valid email</small>
        }
      </div>

      <div class="form-group">
        <label>Password</label>
        <input formControlName="password" type="password">
      </div>

      <button type="submit" [disabled]="signupForm.invalid">Sign Up</button>

      <pre>{{ signupForm.value | json }}</pre>
      <pre>Valid: {{ signupForm.valid }}</pre>
    </form>
  `
})
export class SignupComponent {
  // Form is defined in TypeScript — full control!
  signupForm = new FormGroup({
    name: new FormControl('', [
      Validators.required,
      Validators.minLength(3)
    ]),
    email: new FormControl('', [
      Validators.required,
      Validators.email
    ]),
    password: new FormControl('', [
      Validators.required,
      Validators.minLength(8)
    ])
  });

  onSubmit(): void {
    if (this.signupForm.valid) {
      console.log('Form data:', this.signupForm.value);
      // { name: 'John', email: 'john@test.com', password: '12345678' }
    }
  }
}
```

### React Equivalent (react-hook-form)
```tsx
import { useForm } from 'react-hook-form';

function Signup() {
  const { register, handleSubmit, formState: { errors, isValid } } = useForm();

  const onSubmit = (data: any) => console.log(data);

  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <input {...register('name', { required: true, minLength: 3 })} />
      {errors.name && <span>Name error</span>}

      <input {...register('email', { required: true, pattern: /^\S+@\S+$/i })} />
      <input {...register('password', { required: true, minLength: 8 })} type="password" />

      <button disabled={!isValid}>Sign Up</button>
    </form>
  );
}
```

---

## 12.3 FormBuilder — Cleaner Syntax

`FormBuilder` is a shorthand for creating forms:

```typescript
import { Component, inject } from '@angular/core';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';

@Component({
  selector: 'app-signup',
  standalone: true,
  imports: [ReactiveFormsModule],
  template: `...same template as above...`
})
export class SignupComponent {
  private fb = inject(FormBuilder);

  // Much cleaner than new FormGroup/FormControl!
  signupForm = this.fb.group({
    name: ['', [Validators.required, Validators.minLength(3)]],
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]]
  });

  onSubmit(): void {
    console.log(this.signupForm.value);
  }
}
```

---

## 12.4 Typed Forms (Angular 14+)

Angular 14 introduced strictly typed reactive forms:

```typescript
signupForm = this.fb.group({
  name: ['', Validators.required],     // type: string
  email: ['', Validators.email],       // type: string
  age: [0, Validators.min(18)],        // type: number
  isAdmin: [false]                     // type: boolean
});

// TypeScript knows the types!
const name: string = this.signupForm.value.name!;
const age: number = this.signupForm.value.age!;
// this.signupForm.value.nonExistent  ← TypeScript ERROR
```

---

## 12.5 Accessing Form Controls — Helper Getter

```typescript
@Component({
  template: `
    <!-- Without helper: verbose -->
    @if (form.get('email')?.errors?.['required']) { ... }

    <!-- With helper: cleaner -->
    @if (f['email'].errors?.['required']) { ... }
  `
})
export class MyComponent {
  form = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', Validators.required]
  });

  // Helper getter
  get f() {
    return this.form.controls;
  }

  // Usage in TS:
  // this.f.email.value
  // this.f.email.valid
  // this.f.email.errors
}
```

---

## 12.6 Nested Form Groups

### Angular
```typescript
@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="profileForm" (ngSubmit)="save()">
      <h3>Personal Info</h3>
      <input formControlName="firstName" placeholder="First name">
      <input formControlName="lastName" placeholder="Last name">

      <!-- Nested group -->
      <h3>Address</h3>
      <div formGroupName="address">
        <input formControlName="street" placeholder="Street">
        <input formControlName="city" placeholder="City">
        <input formControlName="zip" placeholder="ZIP">
        <select formControlName="country">
          <option value="US">United States</option>
          <option value="UK">United Kingdom</option>
          <option value="IN">India</option>
        </select>
      </div>

      <button type="submit">Save</button>
    </form>
  `
})
export class ProfileComponent {
  private fb = inject(FormBuilder);

  profileForm = this.fb.group({
    firstName: ['', Validators.required],
    lastName: ['', Validators.required],
    address: this.fb.group({
      street: [''],
      city: ['', Validators.required],
      zip: ['', Validators.pattern('[0-9]{5}')],
      country: ['US']
    })
  });

  save(): void {
    console.log(this.profileForm.value);
    // {
    //   firstName: 'John',
    //   lastName: 'Doe',
    //   address: { street: '123 Main', city: 'NYC', zip: '10001', country: 'US' }
    // }
  }
}
```

---

## 12.7 FormArray — Dynamic Fields

This is where reactive forms really shine — adding/removing fields dynamically.

### Angular
```typescript
import { Component, inject } from '@angular/core';
import { ReactiveFormsModule, FormBuilder, FormArray, Validators } from '@angular/forms';

@Component({
  selector: 'app-skills-form',
  standalone: true,
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="form" (ngSubmit)="save()">
      <input formControlName="name" placeholder="Your name">

      <h3>Skills</h3>
      <div formArrayName="skills">
        @for (skill of skills.controls; track $index; let i = $index) {
          <div class="skill-row">
            <input [formControlName]="i" [placeholder]="'Skill ' + (i + 1)">
            <button type="button" (click)="removeSkill(i)">Remove</button>
          </div>
        }
      </div>

      <button type="button" (click)="addSkill()">+ Add Skill</button>
      <button type="submit">Save</button>

      <pre>{{ form.value | json }}</pre>
    </form>
  `
})
export class SkillsFormComponent {
  private fb = inject(FormBuilder);

  form = this.fb.group({
    name: ['', Validators.required],
    skills: this.fb.array([
      this.fb.control('', Validators.required)   // Start with one skill
    ])
  });

  get skills(): FormArray {
    return this.form.get('skills') as FormArray;
  }

  addSkill(): void {
    this.skills.push(this.fb.control('', Validators.required));
  }

  removeSkill(index: number): void {
    this.skills.removeAt(index);
  }

  save(): void {
    console.log(this.form.value);
    // { name: 'John', skills: ['Angular', 'React', 'Node'] }
  }
}
```

### React Equivalent
```tsx
function SkillsForm() {
  const [name, setName] = useState('');
  const [skills, setSkills] = useState(['']);

  const addSkill = () => setSkills([...skills, '']);
  const removeSkill = (i: number) => setSkills(skills.filter((_, idx) => idx !== i));
  const updateSkill = (i: number, val: string) => {
    const updated = [...skills];
    updated[i] = val;
    setSkills(updated);
  };

  return (
    <form>
      <input value={name} onChange={e => setName(e.target.value)} />
      {skills.map((skill, i) => (
        <div key={i}>
          <input value={skill} onChange={e => updateSkill(i, e.target.value)} />
          <button type="button" onClick={() => removeSkill(i)}>Remove</button>
        </div>
      ))}
      <button type="button" onClick={addSkill}>+ Add Skill</button>
    </form>
  );
}
```

---

## 12.8 Custom Validators

```typescript
import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';

// Validator function
export function noWhitespace(): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    if (control.value && control.value.trim().length === 0) {
      return { whitespace: true };
    }
    return null;
  };
}

// Password strength validator
export function strongPassword(): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const value = control.value;
    if (!value) return null;

    const hasUpperCase = /[A-Z]/.test(value);
    const hasLowerCase = /[a-z]/.test(value);
    const hasNumber = /[0-9]/.test(value);
    const hasSpecial = /[!@#$%^&*]/.test(value);

    const valid = hasUpperCase && hasLowerCase && hasNumber && hasSpecial;
    return valid ? null : {
      strongPassword: {
        hasUpperCase, hasLowerCase, hasNumber, hasSpecial
      }
    };
  };
}

// Cross-field validator (passwords match)
export function passwordsMatch(): ValidatorFn {
  return (group: AbstractControl): ValidationErrors | null => {
    const password = group.get('password')?.value;
    const confirm = group.get('confirmPassword')?.value;
    return password === confirm ? null : { passwordsMismatch: true };
  };
}
```

### Using Custom Validators
```typescript
form = this.fb.group({
  username: ['', [Validators.required, noWhitespace()]],
  password: ['', [Validators.required, Validators.minLength(8), strongPassword()]],
  confirmPassword: ['', Validators.required]
}, {
  validators: passwordsMatch()   // Cross-field validator on the group
});
```

```html
@if (form.errors?.['passwordsMismatch'] && form.get('confirmPassword')?.touched) {
  <small class="error">Passwords do not match</small>
}

@if (form.get('password')?.errors?.['strongPassword']; as passErr) {
  <ul class="error">
    @if (!passErr.hasUpperCase) { <li>Needs uppercase letter</li> }
    @if (!passErr.hasLowerCase) { <li>Needs lowercase letter</li> }
    @if (!passErr.hasNumber) { <li>Needs a number</li> }
    @if (!passErr.hasSpecial) { <li>Needs special character (!@#$%^&*)</li> }
  </ul>
}
```

---

## 12.9 Reacting to Form Value Changes

```typescript
export class SearchComponent implements OnInit {
  searchForm = this.fb.group({
    query: [''],
    category: ['all'],
    sortBy: ['relevance']
  });

  ngOnInit(): void {
    // Watch specific control
    this.searchForm.get('query')?.valueChanges.pipe(
      debounceTime(300),
      distinctUntilChanged()
    ).subscribe(value => {
      console.log('Search:', value);
      this.search(value!);
    });

    // Watch entire form
    this.searchForm.valueChanges.subscribe(formValue => {
      console.log('Form changed:', formValue);
    });

    // Watch form status changes
    this.searchForm.statusChanges.subscribe(status => {
      console.log('Form status:', status); // 'VALID' | 'INVALID' | 'PENDING'
    });
  }
}
```

---

## 12.10 Setting and Patching Values

```typescript
// Set all values (must provide ALL fields)
this.form.setValue({
  name: 'John',
  email: 'john@test.com',
  password: 'secret123'
});

// Patch some values (partial update)
this.form.patchValue({
  name: 'John',
  email: 'john@test.com'
  // password not required
});

// Reset form
this.form.reset();

// Reset with specific values
this.form.reset({ name: '', email: '', password: '' });

// Disable/enable fields
this.form.get('email')?.disable();
this.form.get('email')?.enable();
```

---

## Summary

| Concept | Angular Reactive Forms | React (react-hook-form) |
|---------|----------------------|------------------------|
| Define form | `fb.group({...})` | `useForm()` |
| Bind to template | `[formGroup]`, `formControlName` | `register('field')` |
| Validators | `Validators.required` etc. | `{ required: true }` |
| Custom validators | `ValidatorFn` | Custom validate function |
| Dynamic fields | `FormArray` | `useFieldArray` |
| Watch changes | `valueChanges` Observable | `watch()` |
| Set values | `setValue()` / `patchValue()` | `setValue()` / `reset()` |
| Nested forms | `formGroupName` | Dot notation `'address.city'` |

---

## Exercise

1. Build a user registration form with nested address group and dynamic phone numbers (FormArray)
2. Create a custom validator for "unique username" (async — simulated API check)
3. Build a survey builder where you can dynamically add/remove questions

**Next Chapter:** [HTTP Client →](13-http-client.md)
