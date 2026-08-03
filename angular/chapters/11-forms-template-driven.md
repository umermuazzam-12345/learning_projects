# Chapter 11: Forms — Template-Driven

Angular has two approaches to forms: **Template-Driven** (simple, like HTML) and **Reactive** (powerful, TypeScript-centric). This chapter covers template-driven forms.

---

## 11.1 Template-Driven vs Reactive — Overview

| Feature | Template-Driven | Reactive |
|---------|----------------|----------|
| Complexity | Simple forms | Complex forms |
| Logic location | Template (HTML) | Component (TypeScript) |
| Data binding | Two-way `[(ngModel)]` | FormControl objects |
| Validation | HTML attributes + directives | Validator functions |
| Dynamic fields | Hard | Easy |
| Testing | Harder (needs DOM) | Easier (pure TS) |
| React analogy | Uncontrolled inputs | Controlled inputs |

---

## 11.2 Basic Template-Driven Form

### Angular
```typescript
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';  // Required!

@Component({
  selector: 'app-signup',
  standalone: true,
  imports: [FormsModule],
  template: `
    <form #signupForm="ngForm" (ngSubmit)="onSubmit(signupForm)">
      <div class="form-group">
        <label for="name">Name</label>
        <input id="name"
               name="name"
               [(ngModel)]="user.name"
               required
               minlength="3"
               #nameInput="ngModel">
        <!-- Show error only if touched and invalid -->
        @if (nameInput.invalid && nameInput.touched) {
          <div class="error">
            @if (nameInput.errors?.['required']) {
              <span>Name is required</span>
            }
            @if (nameInput.errors?.['minlength']) {
              <span>Name must be at least 3 characters</span>
            }
          </div>
        }
      </div>

      <div class="form-group">
        <label for="email">Email</label>
        <input id="email"
               name="email"
               type="email"
               [(ngModel)]="user.email"
               required
               email
               #emailInput="ngModel">
        @if (emailInput.invalid && emailInput.touched) {
          <div class="error">
            @if (emailInput.errors?.['required']) {
              <span>Email is required</span>
            }
            @if (emailInput.errors?.['email']) {
              <span>Invalid email format</span>
            }
          </div>
        }
      </div>

      <div class="form-group">
        <label for="password">Password</label>
        <input id="password"
               name="password"
               type="password"
               [(ngModel)]="user.password"
               required
               minlength="8"
               #passInput="ngModel">
        @if (passInput.invalid && passInput.touched) {
          <div class="error">Password must be at least 8 characters</div>
        }
      </div>

      <button type="submit" [disabled]="signupForm.invalid">
        Sign Up
      </button>

      <!-- Debug: Show form state -->
      <pre>Form Valid: {{ signupForm.valid }}</pre>
      <pre>Form Value: {{ signupForm.value | json }}</pre>
    </form>
  `
})
export class SignupComponent {
  user = {
    name: '',
    email: '',
    password: ''
  };

  onSubmit(form: any): void {
    if (form.valid) {
      console.log('Form submitted:', this.user);
      // Send to API...
    }
  }
}
```

### React Equivalent
```tsx
function Signup() {
  const [user, setUser] = useState({ name: '', email: '', password: '' });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [touched, setTouched] = useState<Record<string, boolean>>({});

  const validate = () => {
    const newErrors: Record<string, string> = {};
    if (!user.name) newErrors.name = 'Name is required';
    else if (user.name.length < 3) newErrors.name = 'Min 3 characters';
    if (!user.email) newErrors.email = 'Email is required';
    if (!user.password || user.password.length < 8) newErrors.password = 'Min 8 characters';
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (validate()) console.log('Submitted:', user);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        value={user.name}
        onChange={e => setUser({ ...user, name: e.target.value })}
        onBlur={() => setTouched({ ...touched, name: true })}
      />
      {touched.name && errors.name && <span className="error">{errors.name}</span>}
      {/* ... repeat for each field */}
      <button type="submit">Sign Up</button>
    </form>
  );
}
```

**Angular Advantage:** Built-in validation directives (`required`, `minlength`, `email`) with automatic error states. React needs manual validation or a library like Formik/Yup.

---

## 11.3 Form States & CSS Classes

Angular automatically adds CSS classes to form elements based on their state:

| State | True Class | False Class |
|-------|-----------|-------------|
| Visited | `ng-touched` | `ng-untouched` |
| Changed | `ng-dirty` | `ng-pristine` |
| Valid | `ng-valid` | `ng-invalid` |

```css
/* Style invalid touched inputs with a red border */
input.ng-invalid.ng-touched {
  border: 2px solid red;
}

/* Style valid inputs with green */
input.ng-valid.ng-dirty {
  border: 2px solid green;
}
```

---

## 11.4 Built-in Validators

```html
<!-- required — field must not be empty -->
<input [(ngModel)]="name" required>

<!-- minlength / maxlength -->
<input [(ngModel)]="name" minlength="3" maxlength="50">

<!-- min / max (numbers) -->
<input type="number" [(ngModel)]="age" min="18" max="120">

<!-- email — must be valid email format -->
<input [(ngModel)]="email" email>

<!-- pattern — regex pattern -->
<input [(ngModel)]="phone" pattern="[0-9]{10}">
```

---

## 11.5 Select, Radio, Checkbox

### Angular
```typescript
@Component({
  selector: 'app-preferences',
  standalone: true,
  imports: [FormsModule],
  template: `
    <form #form="ngForm" (ngSubmit)="save()">
      <!-- Select dropdown -->
      <label>Country</label>
      <select name="country" [(ngModel)]="prefs.country" required>
        <option value="" disabled>Select a country</option>
        @for (c of countries; track c.code) {
          <option [value]="c.code">{{ c.name }}</option>
        }
      </select>

      <!-- Radio buttons -->
      <label>Theme</label>
      <div>
        <label>
          <input type="radio" name="theme" [(ngModel)]="prefs.theme" value="light">
          Light
        </label>
        <label>
          <input type="radio" name="theme" [(ngModel)]="prefs.theme" value="dark">
          Dark
        </label>
      </div>

      <!-- Checkboxes -->
      <label>
        <input type="checkbox" name="newsletter" [(ngModel)]="prefs.newsletter">
        Subscribe to newsletter
      </label>

      <!-- Multiple checkboxes -->
      <label>Interests</label>
      @for (interest of availableInterests; track interest) {
        <label>
          <input type="checkbox"
                 [checked]="prefs.interests.includes(interest)"
                 (change)="toggleInterest(interest)">
          {{ interest }}
        </label>
      }

      <button type="submit" [disabled]="form.invalid">Save</button>
    </form>

    <pre>{{ prefs | json }}</pre>
  `
})
export class PreferencesComponent {
  countries = [
    { code: 'US', name: 'United States' },
    { code: 'UK', name: 'United Kingdom' },
    { code: 'IN', name: 'India' },
  ];

  availableInterests = ['Sports', 'Music', 'Tech', 'Travel'];

  prefs = {
    country: '',
    theme: 'light',
    newsletter: false,
    interests: [] as string[]
  };

  toggleInterest(interest: string): void {
    const idx = this.prefs.interests.indexOf(interest);
    if (idx > -1) {
      this.prefs.interests.splice(idx, 1);
    } else {
      this.prefs.interests.push(interest);
    }
  }

  save(): void {
    console.log('Saving preferences:', this.prefs);
  }
}
```

---

## 11.6 Complete Form Example — Contact Form

### Angular
```typescript
import { Component, ViewChild } from '@angular/core';
import { FormsModule, NgForm } from '@angular/forms';

@Component({
  selector: 'app-contact-form',
  standalone: true,
  imports: [FormsModule],
  template: `
    <h2>Contact Us</h2>

    @if (submitted) {
      <div class="success">
        Thank you, {{ model.name }}! We'll respond to {{ model.email }} shortly.
        <button (click)="resetForm()">Send Another</button>
      </div>
    } @else {
      <form #contactForm="ngForm" (ngSubmit)="onSubmit()">
        <div class="form-group">
          <label>Name *</label>
          <input name="name" [(ngModel)]="model.name"
                 required minlength="2" #name="ngModel">
          @if (name.invalid && name.touched) {
            <small class="error">
              {{ name.errors?.['required'] ? 'Name is required' : 'Min 2 characters' }}
            </small>
          }
        </div>

        <div class="form-group">
          <label>Email *</label>
          <input name="email" type="email" [(ngModel)]="model.email"
                 required email #email="ngModel">
          @if (email.invalid && email.touched) {
            <small class="error">Please enter a valid email</small>
          }
        </div>

        <div class="form-group">
          <label>Subject</label>
          <select name="subject" [(ngModel)]="model.subject" required>
            <option value="" disabled>Choose a subject</option>
            <option value="general">General Inquiry</option>
            <option value="support">Technical Support</option>
            <option value="billing">Billing</option>
          </select>
        </div>

        <div class="form-group">
          <label>Message *</label>
          <textarea name="message" [(ngModel)]="model.message"
                    required minlength="10" rows="5" #msg="ngModel"></textarea>
          @if (msg.invalid && msg.touched) {
            <small class="error">Message must be at least 10 characters</small>
          }
        </div>

        <div class="form-group">
          <label>
            <input type="checkbox" name="agree" [(ngModel)]="model.agree" required>
            I agree to the terms
          </label>
        </div>

        <button type="submit" [disabled]="contactForm.invalid">
          Send Message
        </button>
      </form>
    }
  `
})
export class ContactFormComponent {
  @ViewChild('contactForm') form!: NgForm;
  submitted = false;

  model = {
    name: '',
    email: '',
    subject: '',
    message: '',
    agree: false
  };

  onSubmit(): void {
    console.log('Submitting:', this.model);
    this.submitted = true;
  }

  resetForm(): void {
    this.submitted = false;
    this.model = { name: '', email: '', subject: '', message: '', agree: false };
    this.form.resetForm();
  }
}
```

---

## Summary

| Concept | Angular Template-Driven | React |
|---------|------------------------|-------|
| Form module | `FormsModule` | N/A |
| Two-way binding | `[(ngModel)]="val"` | `value` + `onChange` |
| Form reference | `#form="ngForm"` | `useRef` |
| Field reference | `#field="ngModel"` | Per-field state |
| Validation | HTML attributes (`required`, `email`) | Manual / Formik / Yup |
| Error display | `field.errors?.['required']` | Custom error state |
| Form state | `form.valid`, `form.dirty` | Manual tracking |
| CSS classes | Automatic `ng-valid`, `ng-touched` | Manual class toggling |
| Submit | `(ngSubmit)="handler()"` | `onSubmit={handler}` |

---

## Exercise

1. Build a registration form with name, email, password, confirm password, and terms checkbox
2. Add validation: matching passwords, strong password pattern
3. Show a summary card of the entered data below the form (live preview)

**Next Chapter:** [Forms — Reactive →](12-forms-reactive.md)
