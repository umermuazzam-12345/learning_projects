# Chapter 1: JavaScript Interview Preparation (MERN Stack)

> Comprehensive guide for developers with 2+ years of experience preparing for MERN stack interviews.

---

## Table of Contents

1. [Core JavaScript Concepts](#1-core-javascript-concepts)
2. [ES6+ Features](#2-es6-features)
3. [Asynchronous JavaScript](#3-asynchronous-javascript)
4. [Advanced Topics](#4-advanced-topics)
5. [Common Interview Questions (30+)](#5-common-interview-questions)
6. [Coding Challenges (10+)](#6-coding-challenges)

---

## 1. Core JavaScript Concepts

### 1.1 var / let / const

These three keywords declare variables, but they behave very differently in terms of scope, hoisting, and reassignment.

| Feature | `var` | `let` | `const` |
|---|---|---|---|
| Scope | Function-scoped | Block-scoped | Block-scoped |
| Hoisting | Yes (initialized as `undefined`) | Yes (Temporal Dead Zone) | Yes (Temporal Dead Zone) |
| Reassignment | Yes | Yes | No |
| Redeclaration | Yes (same scope) | No | No |

```javascript
// --- Scope Difference ---
function scopeDemo() {
  if (true) {
    var a = 10;    // function-scoped: accessible outside this block
    let b = 20;    // block-scoped: only inside this if-block
    const c = 30;  // block-scoped: only inside this if-block
  }
  console.log(a); // 10
  console.log(b); // ReferenceError: b is not defined
  console.log(c); // ReferenceError: c is not defined
}

// --- Hoisting Difference ---
console.log(x); // undefined (var is hoisted and initialized to undefined)
var x = 5;

console.log(y); // ReferenceError: Cannot access 'y' before initialization
let y = 5;      // let is hoisted but NOT initialized (Temporal Dead Zone)

console.log(z); // ReferenceError: Cannot access 'z' before initialization
const z = 5;    // same TDZ behavior as let

// --- Redeclaration ---
var a = 1;
var a = 2; // OK with var

let b = 1;
let b = 2; // SyntaxError: Identifier 'b' has already been declared

// --- const with objects (reference is constant, not the value) ---
const obj = { name: "Alice" };
obj.name = "Bob";       // OK: mutating the object is allowed
obj.age = 25;           // OK: adding properties is allowed
obj = { name: "Eve" };  // TypeError: Assignment to constant variable

const arr = [1, 2, 3];
arr.push(4);    // OK: [1, 2, 3, 4]
arr = [5, 6];   // TypeError: Assignment to constant variable

// --- Classic Interview Trap: var in a loop ---
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 100);
}
// Output: 3, 3, 3 (var is function-scoped, all closures share the same i)

for (let i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 100);
}
// Output: 0, 1, 2 (let creates a new binding for each iteration)
```

---

### 1.2 Hoisting

Hoisting is JavaScript's behavior of moving declarations to the top of their scope during the compile phase. Only the **declarations** are hoisted, not the **initializations**.

#### Variable Hoisting

```javascript
console.log(a); // undefined
var a = 10;

// The engine sees this as:
// var a;            <-- declaration hoisted
// console.log(a);  <-- undefined
// a = 10;          <-- initialization stays in place

// let and const are hoisted too, but they sit in the Temporal Dead Zone (TDZ)
// from the start of the block until the declaration is encountered.
{
  // TDZ for myLet starts here
  console.log(myLet); // ReferenceError
  let myLet = 42;     // TDZ ends here
}
```

#### Function Hoisting

```javascript
// Function declarations are fully hoisted (both name AND body).
greet(); // "Hello!"
function greet() {
  console.log("Hello!");
}

// Function expressions are NOT fully hoisted.
sayHi(); // TypeError: sayHi is not a function
var sayHi = function () {
  console.log("Hi!");
};
// var sayHi is hoisted as undefined, so calling it throws TypeError.

// Arrow functions assigned to let/const: ReferenceError due to TDZ
sayBye(); // ReferenceError: Cannot access 'sayBye' before initialization
const sayBye = () => console.log("Bye!");
```

#### Hoisting Priority

When both a variable and function share the same name, the function declaration takes priority:

```javascript
console.log(typeof foo); // "function"
var foo = "hello";
function foo() {
  return "world";
}
console.log(typeof foo); // "string" (the assignment runs after hoisting)
```

---

### 1.3 Closures

A **closure** is a function that retains access to its outer (enclosing) scope even after the outer function has returned.

```javascript
function outer() {
  let count = 0; // This variable is "closed over"
  return function inner() {
    count++;
    return count;
  };
}

const counter = outer();
console.log(counter()); // 1
console.log(counter()); // 2
console.log(counter()); // 3
// The inner function still has access to 'count' even though outer() has finished.
```

#### Practical Example 1: Private Variables (Module Pattern)

```javascript
function createBankAccount(initialBalance) {
  let balance = initialBalance; // private variable

  return {
    deposit(amount) {
      balance += amount;
      return balance;
    },
    withdraw(amount) {
      if (amount > balance) throw new Error("Insufficient funds");
      balance -= amount;
      return balance;
    },
    getBalance() {
      return balance;
    },
  };
}

const account = createBankAccount(100);
console.log(account.getBalance()); // 100
account.deposit(50);               // 150
account.withdraw(30);              // 120
// account.balance is undefined -- truly private
```

#### Practical Example 2: Function Factory

```javascript
function multiplier(factor) {
  return function (number) {
    return number * factor;
  };
}

const double = multiplier(2);
const triple = multiplier(3);

console.log(double(5));  // 10
console.log(triple(5));  // 15
```

#### Practical Example 3: Event Handlers

```javascript
function setupButtons() {
  for (let i = 1; i <= 3; i++) {
    document.getElementById(`btn${i}`).addEventListener("click", function () {
      console.log(`Button ${i} clicked`);
      // Each closure captures its own 'i' because of let's block scoping
    });
  }
}
```

#### Practical Example 4: Memoization via Closure

```javascript
function memoize(fn) {
  const cache = {}; // closed over
  return function (...args) {
    const key = JSON.stringify(args);
    if (cache[key] !== undefined) {
      console.log("From cache");
      return cache[key];
    }
    const result = fn(...args);
    cache[key] = result;
    return result;
  };
}

const expensiveAdd = memoize((a, b) => a + b);
expensiveAdd(1, 2); // computes: 3
expensiveAdd(1, 2); // "From cache" -> 3
```

---

### 1.4 The Event Loop, Call Stack, Callback Queue, Microtask Queue

JavaScript is **single-threaded** but achieves concurrency through the event loop.

```
   +-----------------+
   |   Call Stack     |   <-- Executes synchronous code (LIFO)
   +-----------------+
          |
          v
   +-----------------+
   |   Event Loop     |   <-- Checks: Is the call stack empty?
   +-----------------+
        /         \
       v           v
+-----------+  +----------------+
| Microtask |  | Macrotask      |
| Queue     |  | (Callback)     |
| (higher   |  | Queue          |
| priority) |  | (lower         |
+-----------+  |  priority)     |
               +----------------+
```

**Call Stack**: Where function execution contexts are stacked. When a function is called, it is pushed on. When it returns, it is popped off.

**Web APIs / Node APIs**: Handle async operations (setTimeout, fetch, DOM events) outside the call stack.

**Microtask Queue** (higher priority): `Promise.then/catch/finally`, `queueMicrotask`, `MutationObserver`. Drained completely before any macrotask runs.

**Macrotask (Callback) Queue** (lower priority): `setTimeout`, `setInterval`, `setImmediate` (Node), I/O callbacks, UI rendering callbacks.

**Event Loop Algorithm**:
1. Execute everything in the call stack.
2. When the stack is empty, drain the entire microtask queue.
3. Pick ONE macrotask from the callback queue, execute it.
4. Go back to step 2 (drain microtasks again).
5. Repeat.

```javascript
console.log("1: Start");

setTimeout(() => {
  console.log("2: setTimeout (macrotask)");
}, 0);

Promise.resolve().then(() => {
  console.log("3: Promise.then (microtask)");
});

queueMicrotask(() => {
  console.log("4: queueMicrotask (microtask)");
});

console.log("5: End");

// Output:
// 1: Start
// 5: End
// 3: Promise.then (microtask)
// 4: queueMicrotask (microtask)
// 2: setTimeout (macrotask)
```

#### Nested Microtasks

```javascript
Promise.resolve()
  .then(() => {
    console.log("A");
    Promise.resolve().then(() => console.log("B"));
  })
  .then(() => console.log("C"));

// Output: A, B, C
// "B" runs before "C" because the microtask queue is drained fully
// before moving to the next .then() in the chain.
```

#### Complex Example

```javascript
console.log("script start");

setTimeout(() => {
  console.log("setTimeout 1");
  Promise.resolve().then(() => console.log("promise inside setTimeout"));
}, 0);

setTimeout(() => {
  console.log("setTimeout 2");
}, 0);

Promise.resolve()
  .then(() => console.log("promise 1"))
  .then(() => console.log("promise 2"));

console.log("script end");

// Output:
// script start
// script end
// promise 1
// promise 2
// setTimeout 1
// promise inside setTimeout
// setTimeout 2
```

---

### 1.5 Prototypal Inheritance and the Prototype Chain

Every JavaScript object has an internal `[[Prototype]]` link (accessible via `__proto__` or `Object.getPrototypeOf()`). When you access a property that does not exist on the object, the engine walks up the prototype chain.

```javascript
const animal = {
  alive: true,
  speak() {
    return `${this.name} makes a sound`;
  },
};

const dog = Object.create(animal); // dog's [[Prototype]] -> animal
dog.name = "Rex";
dog.bark = function () {
  return "Woof!";
};

console.log(dog.bark());   // "Woof!" (own property)
console.log(dog.speak());  // "Rex makes a sound" (found on prototype)
console.log(dog.alive);    // true (found on prototype)

// Prototype chain: dog -> animal -> Object.prototype -> null
console.log(dog.hasOwnProperty("name"));  // true
console.log(dog.hasOwnProperty("alive")); // false (it's on the prototype)
```

#### Constructor Functions and Prototypes

```javascript
function Person(name, age) {
  this.name = name;
  this.age = age;
}

// Methods on the prototype are shared across ALL instances (memory efficient)
Person.prototype.greet = function () {
  return `Hi, I'm ${this.name}, age ${this.age}`;
};

const alice = new Person("Alice", 30);
const bob = new Person("Bob", 25);

console.log(alice.greet()); // "Hi, I'm Alice, age 30"
console.log(bob.greet());   // "Hi, I'm Bob, age 25"

// Both share the same greet function
console.log(alice.greet === bob.greet); // true

// Prototype chain: alice -> Person.prototype -> Object.prototype -> null
```

#### ES6 Classes (Syntactic Sugar over Prototypes)

```javascript
class Animal {
  constructor(name) {
    this.name = name;
  }

  speak() {
    return `${this.name} makes a noise`;
  }
}

class Dog extends Animal {
  constructor(name, breed) {
    super(name); // must call super() before using 'this'
    this.breed = breed;
  }

  speak() {
    return `${this.name} barks`;
  }
}

const rex = new Dog("Rex", "Labrador");
console.log(rex.speak());            // "Rex barks"
console.log(rex instanceof Dog);     // true
console.log(rex instanceof Animal);  // true
```

---

### 1.6 The `this` Keyword

`this` is determined by **how** a function is called, not where it is defined (except for arrow functions).

#### Rule 1: Global Context

```javascript
// In a browser (non-strict mode):
console.log(this); // Window object

// In strict mode:
"use strict";
function show() {
  console.log(this); // undefined
}
show();
```

#### Rule 2: Object Method

```javascript
const user = {
  name: "Alice",
  greet() {
    console.log(this.name); // "Alice" -- this is the object before the dot
  },
};
user.greet();

// But if we extract the method:
const greetFn = user.greet;
greetFn(); // undefined (or Window.name in non-strict) -- 'this' is lost
```

#### Rule 3: Arrow Functions (Lexical `this`)

Arrow functions do NOT have their own `this`. They inherit `this` from the enclosing lexical scope.

```javascript
const user = {
  name: "Alice",
  greet: () => {
    console.log(this.name); // undefined -- 'this' is the outer scope (global)
  },
  delayedGreet() {
    setTimeout(() => {
      console.log(this.name); // "Alice" -- arrow fn inherits 'this' from delayedGreet
    }, 100);
  },
};

user.greet();        // undefined
user.delayedGreet(); // "Alice"
```

#### Rule 4: Constructor / Class

```javascript
class Car {
  constructor(brand) {
    this.brand = brand; // 'this' refers to the new instance being created
  }

  drive() {
    console.log(`${this.brand} is driving`);
  }
}

const tesla = new Car("Tesla");
tesla.drive(); // "Tesla is driving"
```

#### Rule 5: bind, call, apply (Explicit Binding)

```javascript
function introduce(greeting, punctuation) {
  console.log(`${greeting}, I'm ${this.name}${punctuation}`);
}

const person = { name: "Alice" };

// call: invokes immediately, args passed individually
introduce.call(person, "Hello", "!");    // "Hello, I'm Alice!"

// apply: invokes immediately, args passed as an array
introduce.apply(person, ["Hi", "."]);    // "Hi, I'm Alice."

// bind: returns a NEW function with 'this' permanently bound
const boundFn = introduce.bind(person, "Hey");
boundFn("?"); // "Hey, I'm Alice?"

// bind is commonly used to fix 'this' in callbacks:
class Timer {
  constructor() {
    this.seconds = 0;
  }
  start() {
    // Without bind, 'this' would be undefined in the callback
    setInterval(this.tick.bind(this), 1000);
  }
  tick() {
    this.seconds++;
    console.log(this.seconds);
  }
}
```

#### Summary Table

| Context | `this` value |
|---|---|
| Global (non-strict) | `window` (browser) / `global` (Node) |
| Global (strict) | `undefined` |
| Object method | The object before the dot |
| Arrow function | Inherited from enclosing scope |
| Constructor / class | The new instance |
| `call` / `apply` | First argument |
| `bind` | First argument (permanently) |
| Event handler (DOM) | The element the event is bound to |

---

### 1.7 Scope Chain and Lexical Scoping

**Lexical scoping** means that a function's scope is determined by where it is **written** in the source code, not where it is called.

The **scope chain** is the list of scopes the engine searches through to resolve a variable.

```javascript
const global = "I am global";

function outer() {
  const outerVar = "I am outer";

  function middle() {
    const middleVar = "I am middle";

    function inner() {
      const innerVar = "I am inner";
      // Scope chain: inner -> middle -> outer -> global
      console.log(innerVar);  // "I am inner"   (own scope)
      console.log(middleVar); // "I am middle"  (parent scope)
      console.log(outerVar);  // "I am outer"   (grandparent scope)
      console.log(global);    // "I am global"  (global scope)
    }

    inner();
  }

  middle();
}

outer();
```

```javascript
// Lexical scope is fixed at write time, not call time:
let x = 10;

function foo() {
  console.log(x); // looks up x in the scope where foo was DEFINED
}

function bar() {
  let x = 20;
  foo(); // still prints 10, NOT 20
}

bar(); // 10
```

---

## 2. ES6+ Features

### 2.1 Destructuring

#### Array Destructuring

```javascript
const colors = ["red", "green", "blue", "yellow"];

const [first, second] = colors;
console.log(first, second); // "red" "green"

// Skip elements
const [, , third] = colors;
console.log(third); // "blue"

// Rest pattern
const [head, ...tail] = colors;
console.log(head); // "red"
console.log(tail); // ["green", "blue", "yellow"]

// Default values
const [a = 1, b = 2, c = 3] = [10];
console.log(a, b, c); // 10, 2, 3

// Swapping variables
let x = 1,
  y = 2;
[x, y] = [y, x];
console.log(x, y); // 2, 1
```

#### Object Destructuring

```javascript
const user = { name: "Alice", age: 30, city: "NYC", country: "US" };

// Basic
const { name, age } = user;
console.log(name, age); // "Alice" 30

// Rename (alias)
const { name: userName, age: userAge } = user;
console.log(userName, userAge); // "Alice" 30

// Default values
const { name: n, role = "user" } = user;
console.log(n, role); // "Alice" "user"

// Rest
const { city, ...rest } = user;
console.log(city); // "NYC"
console.log(rest); // { name: "Alice", age: 30, country: "US" }
```

#### Nested Destructuring

```javascript
const company = {
  name: "TechCorp",
  address: {
    street: "123 Main St",
    city: "San Francisco",
    geo: {
      lat: 37.7749,
      lng: -122.4194,
    },
  },
  employees: [
    { id: 1, name: "Alice" },
    { id: 2, name: "Bob" },
  ],
};

// Nested object destructuring
const {
  address: {
    city,
    geo: { lat, lng },
  },
} = company;
console.log(city, lat, lng); // "San Francisco" 37.7749 -122.4194

// Destructuring in function parameters
function printEmployee({ employees: [firstEmployee] }) {
  console.log(firstEmployee.name); // "Alice"
}
printEmployee(company);

// Destructuring with computed property names
const key = "name";
const { [key]: companyName } = company;
console.log(companyName); // "TechCorp"
```

---

### 2.2 Spread and Rest Operators

Both use `...` but in opposite directions: **spread** expands, **rest** collects.

```javascript
// --- Spread: expanding ---

// Arrays
const arr1 = [1, 2, 3];
const arr2 = [4, 5, 6];
const merged = [...arr1, ...arr2]; // [1, 2, 3, 4, 5, 6]

// Shallow clone of array
const clone = [...arr1]; // [1, 2, 3]

// Objects
const defaults = { theme: "dark", lang: "en", fontSize: 14 };
const userPrefs = { theme: "light", fontSize: 16 };
const settings = { ...defaults, ...userPrefs };
// { theme: "light", lang: "en", fontSize: 16 }
// Later spreads overwrite earlier ones

// Function arguments
const nums = [3, 1, 4, 1, 5];
console.log(Math.max(...nums)); // 5

// --- Rest: collecting ---

// Function parameters
function sum(...numbers) {
  return numbers.reduce((acc, n) => acc + n, 0);
}
console.log(sum(1, 2, 3, 4)); // 10

// Remaining arguments
function log(level, ...messages) {
  messages.forEach((msg) => console.log(`[${level}] ${msg}`));
}
log("INFO", "Server started", "Port 3000");
// [INFO] Server started
// [INFO] Port 3000
```

---

### 2.3 Template Literals and Tagged Templates

```javascript
// Basic interpolation
const name = "Alice";
const greeting = `Hello, ${name}! You are ${20 + 5} years old.`;

// Multiline strings
const html = `
  <div class="card">
    <h2>${name}</h2>
    <p>Welcome back!</p>
  </div>
`;

// Expressions inside ${}
const items = ["apple", "banana"];
const list = `Items: ${items.join(", ")}`; // "Items: apple, banana"

// --- Tagged Templates ---
// A tag is a function that processes a template literal

function highlight(strings, ...values) {
  // strings: array of string parts
  // values: array of interpolated expressions
  return strings.reduce((result, str, i) => {
    const value = values[i] !== undefined ? `<mark>${values[i]}</mark>` : "";
    return result + str + value;
  }, "");
}

const user = "Alice";
const action = "logged in";
const message = highlight`User ${user} has ${action} successfully`;
// "User <mark>Alice</mark> has <mark>logged in</mark> successfully"

// Practical tagged template: SQL query sanitization
function sql(strings, ...values) {
  const sanitized = values.map((v) =>
    typeof v === "string" ? v.replace(/'/g, "''") : v
  );
  return strings.reduce((q, str, i) => {
    return q + str + (sanitized[i] !== undefined ? `'${sanitized[i]}'` : "");
  }, "");
}

const userInput = "O'Brien";
const query = sql`SELECT * FROM users WHERE name = ${userInput}`;
// "SELECT * FROM users WHERE name = 'O''Brien'"
```

---

### 2.4 Symbols and Iterators

#### Symbols

Symbols are **unique, immutable** primitive values used as object property keys to avoid collisions.

```javascript
const id1 = Symbol("id");
const id2 = Symbol("id");
console.log(id1 === id2); // false -- every Symbol is unique

// As object keys
const user = {
  name: "Alice",
  [id1]: 101,
};
console.log(user[id1]); // 101
console.log(Object.keys(user)); // ["name"] -- Symbols are not enumerable

// Well-known Symbols
// Symbol.iterator, Symbol.toPrimitive, Symbol.toStringTag, etc.

// Custom Symbol.toPrimitive
class Temperature {
  constructor(celsius) {
    this.celsius = celsius;
  }

  [Symbol.toPrimitive](hint) {
    if (hint === "number") return this.celsius;
    if (hint === "string") return `${this.celsius} C`;
    return this.celsius;
  }
}

const temp = new Temperature(37);
console.log(+temp);     // 37
console.log(`${temp}`); // "37 C"
console.log(temp + 0);  // 37
```

#### Iterators and the Iterable Protocol

```javascript
// An object is iterable if it has a [Symbol.iterator] method
// that returns an iterator (an object with a next() method).

const range = {
  from: 1,
  to: 5,

  [Symbol.iterator]() {
    let current = this.from;
    const last = this.to;
    return {
      next() {
        return current <= last
          ? { value: current++, done: false }
          : { done: true };
      },
    };
  },
};

for (const num of range) {
  console.log(num); // 1, 2, 3, 4, 5
}

console.log([...range]); // [1, 2, 3, 4, 5]
```

---

### 2.5 Generators

Generators are functions that can be paused and resumed. They return an iterator.

```javascript
function* numberGenerator() {
  yield 1;
  yield 2;
  yield 3;
}

const gen = numberGenerator();
console.log(gen.next()); // { value: 1, done: false }
console.log(gen.next()); // { value: 2, done: false }
console.log(gen.next()); // { value: 3, done: false }
console.log(gen.next()); // { value: undefined, done: true }

// Generators are iterable
for (const num of numberGenerator()) {
  console.log(num); // 1, 2, 3
}

// Infinite sequence
function* fibonacci() {
  let [a, b] = [0, 1];
  while (true) {
    yield a;
    [a, b] = [b, a + b];
  }
}

const fib = fibonacci();
console.log(fib.next().value); // 0
console.log(fib.next().value); // 1
console.log(fib.next().value); // 1
console.log(fib.next().value); // 2
console.log(fib.next().value); // 3

// Two-way communication: passing values back into the generator
function* calculator() {
  const a = yield "Enter first number";
  const b = yield "Enter second number";
  yield a + b;
}

const calc = calculator();
console.log(calc.next());     // { value: "Enter first number", done: false }
console.log(calc.next(10));   // { value: "Enter second number", done: false }
console.log(calc.next(20));   // { value: 30, done: false }

// Delegating to another generator with yield*
function* inner() {
  yield "a";
  yield "b";
}

function* outer() {
  yield 1;
  yield* inner(); // delegates to inner
  yield 2;
}

console.log([...outer()]); // [1, "a", "b", 2]
```

---

### 2.6 Proxy and Reflect

**Proxy** wraps an object and lets you intercept and redefine fundamental operations (get, set, has, delete, etc.).

**Reflect** provides the default behavior for those operations.

```javascript
const user = { name: "Alice", age: 30 };

const handler = {
  get(target, prop, receiver) {
    console.log(`Reading property '${prop}'`);
    return Reflect.get(target, prop, receiver);
  },

  set(target, prop, value, receiver) {
    if (prop === "age" && (typeof value !== "number" || value < 0)) {
      throw new TypeError("Age must be a positive number");
    }
    console.log(`Setting '${prop}' to ${value}`);
    return Reflect.set(target, prop, value, receiver);
  },

  has(target, prop) {
    console.log(`Checking if '${prop}' exists`);
    return Reflect.has(target, prop);
  },

  deleteProperty(target, prop) {
    if (prop === "name") {
      throw new Error("Cannot delete name");
    }
    return Reflect.deleteProperty(target, prop);
  },
};

const proxy = new Proxy(user, handler);

proxy.name;          // Logs: Reading property 'name', returns "Alice"
proxy.age = 31;      // Logs: Setting 'age' to 31
proxy.age = -5;      // Throws: TypeError: Age must be a positive number
"name" in proxy;     // Logs: Checking if 'name' exists, returns true
delete proxy.name;   // Throws: Error: Cannot delete name

// Practical use: reactive data (similar to Vue 3's reactivity)
function reactive(obj) {
  return new Proxy(obj, {
    set(target, prop, value) {
      const oldValue = target[prop];
      target[prop] = value;
      if (oldValue !== value) {
        console.log(`${prop} changed from ${oldValue} to ${value}`);
      }
      return true;
    },
  });
}

const state = reactive({ count: 0 });
state.count = 1; // "count changed from 0 to 1"
```

---

### 2.7 Optional Chaining and Nullish Coalescing

```javascript
// --- Optional Chaining (?.) ---
// Safely access deeply nested properties without manual null checks.

const user = {
  name: "Alice",
  address: {
    street: "123 Main St",
  },
};

// Without optional chaining
const zip =
  user && user.address && user.address.zipCode
    ? user.address.zipCode
    : undefined;

// With optional chaining
const zip2 = user?.address?.zipCode; // undefined (no error)

// With methods
const result = user?.getProfile?.(); // undefined if getProfile doesn't exist

// With arrays
const firstItem = user?.orders?.[0]; // undefined if orders doesn't exist

// --- Nullish Coalescing (??) ---
// Returns the right operand when the left is null or undefined (NOT for "" or 0).

const value1 = null ?? "default";    // "default"
const value2 = undefined ?? "default"; // "default"
const value3 = 0 ?? "default";      // 0 (0 is NOT null/undefined)
const value4 = "" ?? "default";     // "" (empty string is NOT null/undefined)
const value5 = false ?? "default";  // false

// Compare with || which treats all falsy values as "missing"
const val1 = 0 || "default";   // "default" (0 is falsy)
const val2 = 0 ?? "default";   // 0 (0 is not null/undefined)

// Combined usage
const config = {
  timeout: 0,
  retries: null,
};

const timeout = config?.timeout ?? 5000; // 0 (respects 0 as a valid value)
const retries = config?.retries ?? 3;    // 3 (null triggers the fallback)

// Nullish coalescing assignment (??=)
let a = null;
a ??= 10;
console.log(a); // 10

let b = 0;
b ??= 10;
console.log(b); // 0 (not reassigned because 0 is not null/undefined)
```

---

### 2.8 WeakMap, WeakSet, Map, Set

#### Map vs Object

```javascript
const map = new Map();

// Any value as key (not just strings)
map.set(1, "number key");
map.set("1", "string key");
map.set(true, "boolean key");
const objKey = { id: 1 };
map.set(objKey, "object key");

console.log(map.get(1));      // "number key"
console.log(map.get("1"));    // "string key"
console.log(map.get(objKey)); // "object key"
console.log(map.size);        // 4

// Iteration (maintains insertion order)
for (const [key, value] of map) {
  console.log(key, "=>", value);
}

// Useful methods
map.has(1);       // true
map.delete(1);    // removes the entry
map.clear();      // removes all entries
```

#### Set

```javascript
const set = new Set([1, 2, 3, 3, 4, 4]);
console.log(set); // Set { 1, 2, 3, 4 }
console.log(set.size); // 4

set.add(5);
set.has(3);    // true
set.delete(3); // removes 3

// Deduplicate an array
const arr = [1, 1, 2, 2, 3, 3];
const unique = [...new Set(arr)]; // [1, 2, 3]

// Set operations
const a = new Set([1, 2, 3, 4]);
const b = new Set([3, 4, 5, 6]);

// Union
const union = new Set([...a, ...b]); // {1, 2, 3, 4, 5, 6}

// Intersection
const intersection = new Set([...a].filter((x) => b.has(x))); // {3, 4}

// Difference
const difference = new Set([...a].filter((x) => !b.has(x))); // {1, 2}
```

#### WeakMap and WeakSet

Keys must be objects. Entries are **weakly held** -- if no other reference to the key exists, it can be garbage collected. Not iterable, no `.size`.

```javascript
// WeakMap: perfect for private data or metadata tied to objects
const privateData = new WeakMap();

class User {
  constructor(name, password) {
    this.name = name;
    privateData.set(this, { password }); // truly private
  }

  checkPassword(pw) {
    return privateData.get(this).password === pw;
  }
}

const user = new User("Alice", "secret123");
console.log(user.checkPassword("secret123")); // true
console.log(user.password); // undefined -- not on the object

// When the User instance is garbage collected, the WeakMap entry is too.

// WeakSet: useful for tracking objects without preventing GC
const visited = new WeakSet();

function processNode(node) {
  if (visited.has(node)) return; // already processed
  visited.add(node);
  // ... process node
}
```

---

## 3. Asynchronous JavaScript

### 3.1 Callbacks and Callback Hell

```javascript
// A callback is a function passed to another function to be executed later.

function fetchUser(id, callback) {
  setTimeout(() => {
    callback(null, { id, name: "Alice" });
  }, 1000);
}

fetchUser(1, (err, user) => {
  if (err) return console.error(err);
  console.log(user); // { id: 1, name: "Alice" }
});

// --- Callback Hell (Pyramid of Doom) ---
// When callbacks nest deeply, code becomes hard to read and maintain.

getUser(userId, (err, user) => {
  if (err) return handleError(err);
  getOrders(user.id, (err, orders) => {
    if (err) return handleError(err);
    getOrderDetails(orders[0].id, (err, details) => {
      if (err) return handleError(err);
      getShippingInfo(details.trackingId, (err, shipping) => {
        if (err) return handleError(err);
        console.log(shipping);
        // And it keeps going...
      });
    });
  });
});

// Problems:
// 1. Hard to read ("pyramid" indentation)
// 2. Hard to handle errors (error handling repeated at every level)
// 3. Hard to compose or reuse
```

---

### 3.2 Promises

A Promise is an object representing the eventual completion or failure of an async operation.

**States**: `pending` -> `fulfilled` (resolved) OR `rejected`. Once settled, the state cannot change.

```javascript
// --- Creating a Promise ---
function fetchData(url) {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      if (url) {
        resolve({ data: "some data from " + url });
      } else {
        reject(new Error("URL is required"));
      }
    }, 1000);
  });
}

// --- Consuming ---
fetchData("https://api.example.com")
  .then((result) => {
    console.log(result); // { data: "some data from ..." }
    return result.data;
  })
  .then((data) => {
    console.log(data); // "some data from ..."
  })
  .catch((err) => {
    console.error(err.message);
  })
  .finally(() => {
    console.log("Done (runs regardless of success or failure)");
  });
```

#### Promise.all

Waits for **all** promises to resolve. Short-circuits on the **first rejection**.

```javascript
const p1 = Promise.resolve(1);
const p2 = Promise.resolve(2);
const p3 = Promise.resolve(3);

Promise.all([p1, p2, p3]).then((results) => {
  console.log(results); // [1, 2, 3]
});

// If any promise rejects:
const p4 = Promise.reject(new Error("Failed"));
Promise.all([p1, p4, p3]).catch((err) => {
  console.error(err.message); // "Failed" -- entire Promise.all rejects
});
```

#### Promise.allSettled

Waits for all promises to settle (fulfill or reject). Never short-circuits.

```javascript
const promises = [
  Promise.resolve("success"),
  Promise.reject(new Error("failure")),
  Promise.resolve("another success"),
];

Promise.allSettled(promises).then((results) => {
  console.log(results);
  // [
  //   { status: "fulfilled", value: "success" },
  //   { status: "rejected", reason: Error: "failure" },
  //   { status: "fulfilled", value: "another success" }
  // ]
});
```

#### Promise.race

Resolves or rejects with the **first** promise to settle.

```javascript
const slow = new Promise((resolve) => setTimeout(() => resolve("slow"), 2000));
const fast = new Promise((resolve) => setTimeout(() => resolve("fast"), 500));

Promise.race([slow, fast]).then((result) => {
  console.log(result); // "fast"
});

// Practical: timeout pattern
function fetchWithTimeout(fetchPromise, timeoutMs) {
  const timeout = new Promise((_, reject) =>
    setTimeout(() => reject(new Error("Timeout")), timeoutMs)
  );
  return Promise.race([fetchPromise, timeout]);
}
```

#### Promise.any

Resolves with the **first fulfilled** promise. Rejects only if ALL promises reject (AggregateError).

```javascript
const p1 = Promise.reject("error 1");
const p2 = new Promise((resolve) => setTimeout(() => resolve("p2"), 200));
const p3 = new Promise((resolve) => setTimeout(() => resolve("p3"), 100));

Promise.any([p1, p2, p3]).then((result) => {
  console.log(result); // "p3" (first to fulfill)
});

// If all reject:
Promise.any([
  Promise.reject("err1"),
  Promise.reject("err2"),
]).catch((err) => {
  console.log(err instanceof AggregateError); // true
  console.log(err.errors); // ["err1", "err2"]
});
```

---

### 3.3 async/await

Syntactic sugar over Promises that makes asynchronous code read like synchronous code.

```javascript
// Basic usage
async function fetchUser(id) {
  const response = await fetch(`/api/users/${id}`);
  const user = await response.json();
  return user; // automatically wrapped in a Promise
}

// Error handling with try/catch
async function getUserData(id) {
  try {
    const user = await fetchUser(id);
    const orders = await fetchOrders(user.id);
    const details = await fetchDetails(orders[0].id);
    return details;
  } catch (error) {
    console.error("Something failed:", error.message);
    throw error; // re-throw if caller needs to handle it
  } finally {
    console.log("Cleanup code runs regardless");
  }
}

// Parallel execution with async/await
async function fetchAllData() {
  // BAD: sequential (each awaits the previous)
  const users = await fetchUsers();   // waits 1s
  const posts = await fetchPosts();   // waits another 1s
  // Total: ~2s

  // GOOD: parallel
  const [users2, posts2] = await Promise.all([fetchUsers(), fetchPosts()]);
  // Total: ~1s (runs concurrently)
}

// Async iteration
async function processItems(items) {
  // Sequential: each item processed one at a time
  for (const item of items) {
    await processItem(item);
  }

  // Parallel: all items processed concurrently
  await Promise.all(items.map((item) => processItem(item)));
}

// Top-level await (ES2022, works in ES Modules)
const config = await loadConfig();
```

---

### 3.4 Microtasks vs Macrotasks

| Microtasks | Macrotasks |
|---|---|
| `Promise.then/catch/finally` | `setTimeout` |
| `queueMicrotask()` | `setInterval` |
| `MutationObserver` | `setImmediate` (Node) |
| `process.nextTick` (Node) | I/O operations |
| | UI rendering events |

**Key Rule**: ALL microtasks are drained before the next macrotask runs.

```javascript
console.log("1: sync");

setTimeout(() => console.log("2: macrotask"), 0);

Promise.resolve().then(() => {
  console.log("3: microtask");
  queueMicrotask(() => console.log("4: nested microtask"));
});

queueMicrotask(() => console.log("5: microtask"));

console.log("6: sync");

// Output:
// 1: sync
// 6: sync
// 3: microtask
// 5: microtask
// 4: nested microtask  <-- nested microtask runs before any macrotask
// 2: macrotask
```

```javascript
// Tricky example: async/await desugared
async function foo() {
  console.log("foo start");
  await bar();
  console.log("foo end"); // This is a microtask (like .then())
}

async function bar() {
  console.log("bar");
}

console.log("script start");
foo();
console.log("script end");

// Output:
// script start
// foo start
// bar
// script end
// foo end
```

---

## 4. Advanced Topics

### 4.1 Debouncing and Throttling

Both limit how often a function executes, but in different ways.

**Debounce**: Delays execution until after a period of inactivity. The timer resets on each call. Use for: search input, window resize, form validation.

**Throttle**: Ensures a function executes at most once every X milliseconds. Use for: scroll handlers, mouse move, API rate limiting.

```javascript
// --- Debounce Implementation ---
function debounce(fn, delay) {
  let timeoutId;
  return function (...args) {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => {
      fn.apply(this, args);
    }, delay);
  };
}

// Usage
const searchInput = document.getElementById("search");
const handleSearch = debounce((event) => {
  console.log("Searching for:", event.target.value);
  // Make API call here
}, 300);
searchInput.addEventListener("input", handleSearch);

// --- Debounce with leading edge option ---
function debounceAdvanced(fn, delay, { leading = false } = {}) {
  let timeoutId;
  let isLeadingInvoked = false;

  return function (...args) {
    clearTimeout(timeoutId);

    if (leading && !isLeadingInvoked) {
      fn.apply(this, args);
      isLeadingInvoked = true;
    }

    timeoutId = setTimeout(() => {
      if (!leading) {
        fn.apply(this, args);
      }
      isLeadingInvoked = false;
    }, delay);
  };
}
```

```javascript
// --- Throttle Implementation ---
function throttle(fn, limit) {
  let inThrottle = false;
  return function (...args) {
    if (!inThrottle) {
      fn.apply(this, args);
      inThrottle = true;
      setTimeout(() => {
        inThrottle = false;
      }, limit);
    }
  };
}

// Usage
const handleScroll = throttle(() => {
  console.log("Scroll position:", window.scrollY);
}, 200);
window.addEventListener("scroll", handleScroll);

// --- Throttle with trailing call ---
function throttleAdvanced(fn, limit) {
  let inThrottle = false;
  let lastArgs = null;
  let lastContext = null;

  return function (...args) {
    if (!inThrottle) {
      fn.apply(this, args);
      inThrottle = true;
      setTimeout(() => {
        inThrottle = false;
        if (lastArgs) {
          fn.apply(lastContext, lastArgs);
          lastArgs = null;
          lastContext = null;
        }
      }, limit);
    } else {
      lastArgs = args;
      lastContext = this;
    }
  };
}
```

---

### 4.2 Currying and Partial Application

**Currying** transforms a function with multiple arguments into a sequence of functions each taking a single argument: `f(a, b, c)` becomes `f(a)(b)(c)`.

**Partial Application** fixes some arguments and returns a function that takes the remaining ones.

```javascript
// --- Currying ---
function curry(fn) {
  return function curried(...args) {
    if (args.length >= fn.length) {
      return fn.apply(this, args);
    }
    return function (...moreArgs) {
      return curried.apply(this, [...args, ...moreArgs]);
    };
  };
}

// Usage
function add(a, b, c) {
  return a + b + c;
}

const curriedAdd = curry(add);
console.log(curriedAdd(1)(2)(3));    // 6
console.log(curriedAdd(1, 2)(3));    // 6
console.log(curriedAdd(1)(2, 3));    // 6
console.log(curriedAdd(1, 2, 3));    // 6

// Practical currying
const multiply = curry((a, b) => a * b);
const double = multiply(2);
const triple = multiply(3);
console.log(double(5));  // 10
console.log(triple(5));  // 15

// --- Partial Application ---
function partial(fn, ...presetArgs) {
  return function (...laterArgs) {
    return fn(...presetArgs, ...laterArgs);
  };
}

function greet(greeting, name, punctuation) {
  return `${greeting}, ${name}${punctuation}`;
}

const greetHello = partial(greet, "Hello");
console.log(greetHello("Alice", "!")); // "Hello, Alice!"

const greetHelloAlice = partial(greet, "Hello", "Alice");
console.log(greetHelloAlice(".")); // "Hello, Alice."

// Using bind for partial application (built-in)
const greetHi = greet.bind(null, "Hi");
console.log(greetHi("Bob", "?")); // "Hi, Bob?"
```

---

### 4.3 Memoization

Cache the results of expensive function calls and return the cached result when the same inputs occur again.

```javascript
function memoize(fn) {
  const cache = new Map();

  return function (...args) {
    const key = JSON.stringify(args);

    if (cache.has(key)) {
      return cache.get(key);
    }

    const result = fn.apply(this, args);
    cache.set(key, result);
    return result;
  };
}

// Usage with Fibonacci
const fibonacci = memoize(function (n) {
  if (n <= 1) return n;
  return fibonacci(n - 1) + fibonacci(n - 2);
});

console.log(fibonacci(50)); // 12586269025 (instant, not exponential time)

// Memoize with a max cache size (LRU-like)
function memoizeWithLimit(fn, maxSize = 100) {
  const cache = new Map();

  return function (...args) {
    const key = JSON.stringify(args);

    if (cache.has(key)) {
      // Move to end (most recently used)
      const value = cache.get(key);
      cache.delete(key);
      cache.set(key, value);
      return value;
    }

    const result = fn.apply(this, args);

    if (cache.size >= maxSize) {
      // Delete oldest entry (first key)
      const firstKey = cache.keys().next().value;
      cache.delete(firstKey);
    }

    cache.set(key, result);
    return result;
  };
}
```

---

### 4.4 Deep Clone vs Shallow Clone

```javascript
// --- Shallow Clone ---
// Copies only the first level. Nested objects are shared references.

const original = {
  name: "Alice",
  address: { city: "NYC" },
  hobbies: ["reading", "coding"],
};

// Shallow clone methods
const clone1 = { ...original };
const clone2 = Object.assign({}, original);

clone1.name = "Bob";           // Does NOT affect original
clone1.address.city = "LA";    // DOES affect original (shared reference!)
console.log(original.address.city); // "LA" -- mutated!

// --- Deep Clone ---

// Method 1: structuredClone (modern, recommended)
const deepClone1 = structuredClone(original);
deepClone1.address.city = "Chicago";
console.log(original.address.city); // "LA" (not affected)

// Method 2: JSON parse/stringify (limited)
const deepClone2 = JSON.parse(JSON.stringify(original));
// Limitations:
// - Loses: functions, undefined, Symbol, Date (becomes string), RegExp, Map, Set
// - Fails on: circular references

// Method 3: Manual recursive deep clone
function deepClone(obj, hash = new WeakMap()) {
  if (obj === null || typeof obj !== "object") return obj;
  if (obj instanceof Date) return new Date(obj);
  if (obj instanceof RegExp) return new RegExp(obj);
  if (obj instanceof Map) {
    const mapClone = new Map();
    hash.set(obj, mapClone);
    obj.forEach((value, key) => {
      mapClone.set(deepClone(key, hash), deepClone(value, hash));
    });
    return mapClone;
  }
  if (obj instanceof Set) {
    const setClone = new Set();
    hash.set(obj, setClone);
    obj.forEach((value) => {
      setClone.add(deepClone(value, hash));
    });
    return setClone;
  }

  // Handle circular references
  if (hash.has(obj)) return hash.get(obj);

  const clone = Array.isArray(obj) ? [] : {};
  hash.set(obj, clone);

  for (const key of Reflect.ownKeys(obj)) {
    clone[key] = deepClone(obj[key], hash);
  }

  return clone;
}

// Test with circular reference
const circular = { name: "test" };
circular.self = circular;
const cloned = deepClone(circular);
console.log(cloned.self === cloned); // true (circular ref preserved)
console.log(cloned === circular);    // false (different object)
```

---

### 4.5 Event Delegation and Bubbling/Capturing

#### Event Propagation Phases

1. **Capturing Phase**: Event travels DOWN from `window` to the target element.
2. **Target Phase**: Event reaches the target element.
3. **Bubbling Phase**: Event travels UP from the target back to `window`.

```javascript
// --- Bubbling (default) ---
// Inner -> Outer
document.getElementById("child").addEventListener("click", () => {
  console.log("child clicked");
});
document.getElementById("parent").addEventListener("click", () => {
  console.log("parent clicked");
});
// Clicking child outputs: "child clicked", "parent clicked"

// --- Capturing ---
// Outer -> Inner (third argument = true)
document.getElementById("parent").addEventListener(
  "click",
  () => {
    console.log("parent (capture)");
  },
  true // or { capture: true }
);

// --- Stop Propagation ---
document.getElementById("child").addEventListener("click", (e) => {
  e.stopPropagation(); // Stops the event from bubbling up
  console.log("Only child handles this");
});

// --- Event Delegation ---
// Instead of adding listeners to every child, add one to the parent.
// This is more memory-efficient and handles dynamically added elements.

const todoList = document.getElementById("todo-list");

// BAD: listener on every item
document.querySelectorAll(".todo-item").forEach((item) => {
  item.addEventListener("click", handleClick); // 100 items = 100 listeners
});

// GOOD: single listener on the parent (event delegation)
todoList.addEventListener("click", (event) => {
  const item = event.target.closest(".todo-item");
  if (!item) return; // Click was not on a todo item

  if (event.target.matches(".delete-btn")) {
    item.remove();
  } else if (event.target.matches(".toggle-btn")) {
    item.classList.toggle("completed");
  }
});
// 1 listener handles all items, even those added later
```

---

### 4.6 Memory Leaks and Garbage Collection

JavaScript uses **mark-and-sweep** garbage collection. Objects are collected when they are no longer reachable from the root (global scope).

#### Common Causes of Memory Leaks

```javascript
// 1. Accidental Global Variables
function leak() {
  leakedVar = "oops"; // Missing var/let/const -> becomes global
}

// 2. Forgotten Timers
const intervalId = setInterval(() => {
  const data = fetchHeavyData();
  console.log(data);
}, 1000);
// If you never call clearInterval(intervalId), this runs forever
// and data cannot be garbage collected.

// Fix:
clearInterval(intervalId); // when no longer needed

// 3. Detached DOM References
const elements = [];
function createElement() {
  const div = document.createElement("div");
  document.body.appendChild(div);
  elements.push(div); // reference stored in array
  document.body.removeChild(div); // removed from DOM but still in array!
}
// Fix: remove from the array too, or use WeakRef

// 4. Closures holding large data
function createHandler() {
  const largeData = new Array(1000000).fill("x"); // 1M items
  return function () {
    // This closure holds a reference to largeData even if it never uses it
    console.log("handler called");
  };
}
// Fix: null out largeData or restructure so closure doesn't capture it

// 5. Event Listeners not removed
class Component {
  constructor() {
    this.handleResize = this.handleResize.bind(this);
    window.addEventListener("resize", this.handleResize);
  }

  handleResize() {
    // ...
  }

  destroy() {
    window.removeEventListener("resize", this.handleResize); // Must clean up
  }
}

// 6. WeakRef and FinalizationRegistry (ES2021)
let target = { name: "heavy object" };
const weakRef = new WeakRef(target);

console.log(weakRef.deref()); // { name: "heavy object" }
target = null; // original reference gone
// After GC runs:
console.log(weakRef.deref()); // undefined (object was collected)
```

---

### 4.7 Web Workers and Service Workers

#### Web Workers

Run JavaScript in a background thread. No access to DOM. Communicate via `postMessage`.

```javascript
// --- main.js ---
const worker = new Worker("worker.js");

worker.postMessage({ type: "CALCULATE", data: [1, 2, 3, 4, 5] });

worker.onmessage = (event) => {
  console.log("Result from worker:", event.data); // 15
};

worker.onerror = (error) => {
  console.error("Worker error:", error.message);
};

// Terminate when done
// worker.terminate();

// --- worker.js ---
self.onmessage = (event) => {
  const { type, data } = event.data;

  if (type === "CALCULATE") {
    // Heavy computation on background thread
    const sum = data.reduce((a, b) => a + b, 0);
    self.postMessage(sum);
  }
};

// --- Shared Worker (shared between multiple tabs/windows) ---
// const shared = new SharedWorker("shared-worker.js");
// shared.port.postMessage("hello");
// shared.port.onmessage = (e) => console.log(e.data);
```

#### Service Workers

A proxy between the browser and the network. Used for caching, offline support, push notifications.

```javascript
// --- Registration (main.js) ---
if ("serviceWorker" in navigator) {
  navigator.serviceWorker
    .register("/sw.js")
    .then((registration) => {
      console.log("SW registered:", registration.scope);
    })
    .catch((err) => {
      console.error("SW registration failed:", err);
    });
}

// --- sw.js (Service Worker) ---
const CACHE_NAME = "v1";
const ASSETS = ["/", "/index.html", "/styles.css", "/app.js"];

// Install: cache static assets
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
  );
});

// Activate: clean up old caches
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))
      )
    )
  );
});

// Fetch: serve from cache, fall back to network
self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches
      .match(event.request)
      .then((cached) => cached || fetch(event.request))
  );
});
```

| Feature | Web Worker | Service Worker |
|---|---|---|
| Purpose | Heavy computations | Network proxy, caching |
| Lifecycle | Lives with the page | Independent of the page |
| DOM Access | No | No |
| HTTPS Required | No | Yes (except localhost) |
| Can intercept requests | No | Yes |

---

### 4.8 Module Systems: CommonJS vs ES Modules

#### CommonJS (CJS) -- Node.js default

```javascript
// math.js
function add(a, b) {
  return a + b;
}

function subtract(a, b) {
  return a - b;
}

module.exports = { add, subtract };
// or: exports.add = add;

// app.js
const { add, subtract } = require("./math");
console.log(add(2, 3)); // 5

// Key characteristics:
// - Synchronous loading
// - require() can be called conditionally (dynamic)
// - module.exports is an object (you can export anything)
// - Evaluated at runtime
// - Circular dependencies: partially resolved (you get what was exported so far)
```

#### ES Modules (ESM) -- Modern standard

```javascript
// math.js
export function add(a, b) {
  return a + b;
}

export function subtract(a, b) {
  return a - b;
}

export default class Calculator {
  // default export (one per module)
}

// app.js
import Calculator, { add, subtract } from "./math.js";
console.log(add(2, 3)); // 5

// Renaming imports
import { add as sum } from "./math.js";

// Import everything
import * as MathUtils from "./math.js";
MathUtils.add(2, 3);

// Dynamic import (code splitting, lazy loading)
async function loadModule() {
  const module = await import("./heavy-module.js");
  module.doSomething();
}

// Key characteristics:
// - Asynchronous loading
// - import/export must be at top level (static, enables tree-shaking)
// - Dynamic import() for conditional loading
// - Live bindings (imports are references, not copies)
// - Strict mode by default
```

#### Comparison Table

| Feature | CommonJS | ES Modules |
|---|---|---|
| Syntax | `require()` / `module.exports` | `import` / `export` |
| Loading | Synchronous | Asynchronous |
| Top-level `this` | `module.exports` | `undefined` |
| Dynamic import | `require()` anywhere | `import()` function |
| Tree-shaking | No (runtime evaluation) | Yes (static analysis) |
| File extension | `.js` or `.cjs` | `.mjs` or `.js` with `"type": "module"` |
| Browser support | No (needs bundler) | Yes (native) |

---

## 5. Common Interview Questions

### Question 1: What is the output?

```javascript
var a = 1;
function foo() {
  console.log(a);
  var a = 2;
  console.log(a);
}
foo();
```

**Answer**: `undefined`, `2`

The `var a` inside `foo()` is hoisted to the top of the function. So the local `a` shadows the global `a`, but its value is `undefined` until the assignment.

---

### Question 2: What is the output?

```javascript
console.log(typeof null);
console.log(typeof undefined);
console.log(typeof NaN);
console.log(null == undefined);
console.log(null === undefined);
console.log(NaN === NaN);
```

**Answer**:
```
"object"        // historical bug in JavaScript
"undefined"
"number"        // NaN is of type number
true            // loose equality: null and undefined are equal
false           // strict equality: different types
false           // NaN is not equal to anything, including itself
```

---

### Question 3: What is the output?

```javascript
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0);
}
```

**Answer**: `3, 3, 3`

`var` is function-scoped. By the time the callbacks run, the loop has completed and `i` is `3`. Fix with `let` (block-scoped) or an IIFE.

---

### Question 4: What is the output?

```javascript
const obj = {
  name: "Alice",
  greet: function () {
    console.log(this.name);
  },
  greetArrow: () => {
    console.log(this.name);
  },
};

obj.greet();
obj.greetArrow();
const { greet } = obj;
greet();
```

**Answer**:
```
"Alice"     // regular function: this = obj
undefined   // arrow function: this = outer scope (global/module)
undefined   // destructured: lost the object context, this = global
```

---

### Question 5: Explain the output.

```javascript
function Person(name) {
  this.name = name;
}

Person.prototype.getName = function () {
  return this.name;
};

const alice = new Person("Alice");
const getName = alice.getName;

console.log(alice.getName());
console.log(getName());
```

**Answer**:
- `alice.getName()`: `"Alice"` -- `this` refers to `alice`.
- `getName()`: `undefined` -- `this` is the global object (or `undefined` in strict mode), which has no `name`.

---

### Question 6: What is the output?

```javascript
console.log([] == ![]);
console.log([] == false);
console.log("" == false);
console.log("" == 0);
console.log(0 == false);
console.log([] == 0);
```

**Answer**: All `true`.

JavaScript's abstract equality (`==`) performs type coercion:
- `![]` is `false` (array is truthy, negated is false)
- `[] == false`: both coerce to `0`
- `""` coerces to `0`, `false` coerces to `0`
- All comparisons end up as `0 == 0`

---

### Question 7: Implement `Promise.all`

```javascript
function promiseAll(promises) {
  return new Promise((resolve, reject) => {
    if (!Array.isArray(promises)) {
      return reject(new TypeError("Argument must be an array"));
    }

    const results = [];
    let resolvedCount = 0;
    const total = promises.length;

    if (total === 0) {
      return resolve([]);
    }

    promises.forEach((promise, index) => {
      Promise.resolve(promise) // Wrap non-promise values
        .then((value) => {
          results[index] = value; // Maintain order
          resolvedCount++;
          if (resolvedCount === total) {
            resolve(results);
          }
        })
        .catch(reject); // First rejection rejects the whole thing
    });
  });
}

// Test
promiseAll([
  Promise.resolve(1),
  new Promise((res) => setTimeout(() => res(2), 100)),
  3, // non-promise value
]).then(console.log); // [1, 2, 3]
```

---

### Question 8: Implement `debounce`

```javascript
function debounce(fn, delay) {
  let timeoutId;

  const debounced = function (...args) {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => {
      fn.apply(this, args);
    }, delay);
  };

  debounced.cancel = function () {
    clearTimeout(timeoutId);
  };

  return debounced;
}
```

---

### Question 9: Implement `throttle`

```javascript
function throttle(fn, limit) {
  let inThrottle = false;
  let lastArgs = null;
  let lastThis = null;

  return function (...args) {
    if (!inThrottle) {
      fn.apply(this, args);
      inThrottle = true;
      setTimeout(() => {
        inThrottle = false;
        if (lastArgs) {
          fn.apply(lastThis, lastArgs);
          lastArgs = null;
          lastThis = null;
        }
      }, limit);
    } else {
      lastArgs = args;
      lastThis = this;
    }
  };
}
```

---

### Question 10: What is the output?

```javascript
const promise = new Promise((resolve) => {
  console.log(1);
  resolve(2);
  console.log(3);
});

promise.then((val) => console.log(val));
console.log(4);
```

**Answer**: `1, 3, 4, 2`

The Promise constructor callback runs synchronously. `resolve(2)` marks the promise as fulfilled but does not stop execution. `.then()` callback goes to the microtask queue.

---

### Question 11: What is the output?

```javascript
console.log("start");

async function asyncFunc() {
  console.log("async start");
  await new Promise((resolve) => {
    console.log("promise");
    resolve();
  });
  console.log("async end");
}

asyncFunc();
console.log("end");
```

**Answer**: `"start"`, `"async start"`, `"promise"`, `"end"`, `"async end"`

Everything before the `await` runs synchronously. After `await`, execution resumes as a microtask.

---

### Question 12: What is the output?

```javascript
let x = 1;

function foo(y = x) {
  let x = 2;
  console.log(y);
}

foo(); // ?
```

**Answer**: `1`

Default parameter values use the scope at the function's location. The local `let x = 2` is not yet declared when the default value is evaluated, so it uses the outer `x = 1`.

---

### Question 13: What is the output?

```javascript
const a = {};
const b = { key: "b" };
const c = { key: "c" };

a[b] = 123;
a[c] = 456;

console.log(a[b]);
```

**Answer**: `456`

Object keys are strings. Both `b` and `c` are converted to `"[object Object]"`. So `a["[object Object]"]` is first set to `123`, then overwritten to `456`.

---

### Question 14: Explain event loop output.

```javascript
setTimeout(() => console.log("A"), 0);
setImmediate(() => console.log("B"));       // Node.js only
process.nextTick(() => console.log("C"));   // Node.js only
Promise.resolve().then(() => console.log("D"));
console.log("E");
```

**Answer** (Node.js):
```
E       // synchronous
C       // process.nextTick (higher priority microtask)
D       // Promise (microtask)
A       // setTimeout (macrotask) -- usually before setImmediate outside I/O
B       // setImmediate (macrotask)
```

Note: The order of A and B can vary when called from the main module (non-deterministic). Inside an I/O callback, `setImmediate` always fires before `setTimeout`.

---

### Question 15: Implement a deep flatten function.

```javascript
function flatten(arr) {
  return arr.reduce((acc, item) => {
    return acc.concat(Array.isArray(item) ? flatten(item) : item);
  }, []);
}

console.log(flatten([1, [2, [3, [4]], 5]])); // [1, 2, 3, 4, 5]

// Alternative using flat()
[1, [2, [3, [4]], 5]].flat(Infinity); // [1, 2, 3, 4, 5]

// Iterative approach (no recursion)
function flattenIterative(arr) {
  const stack = [...arr];
  const result = [];

  while (stack.length) {
    const item = stack.pop();
    if (Array.isArray(item)) {
      stack.push(...item);
    } else {
      result.unshift(item);
    }
  }

  return result;
}
```

---

### Question 16: What is the difference between `Object.freeze()` and `Object.seal()`?

```javascript
// Object.freeze(): No add, no delete, no modify
const frozen = Object.freeze({ name: "Alice", age: 30 });
frozen.name = "Bob";    // silently fails (strict mode: TypeError)
frozen.email = "a@b.c"; // silently fails
delete frozen.age;       // silently fails
console.log(frozen);     // { name: "Alice", age: 30 }

// Object.seal(): No add, no delete, CAN modify existing
const sealed = Object.seal({ name: "Alice", age: 30 });
sealed.name = "Bob";    // OK
sealed.email = "a@b.c"; // silently fails
delete sealed.age;       // silently fails
console.log(sealed);     // { name: "Bob", age: 30 }

// Both are SHALLOW:
const obj = Object.freeze({ nested: { value: 1 } });
obj.nested.value = 2; // This WORKS -- freeze is not deep
console.log(obj.nested.value); // 2
```

---

### Question 17: What is the output?

```javascript
function foo() {
  return
  {
    message: "hello"
  }
}
console.log(foo());
```

**Answer**: `undefined`

Automatic Semicolon Insertion (ASI) inserts a semicolon after `return` because it is followed by a line break. The object literal is never reached. Fix: put `{` on the same line as `return`.

---

### Question 18: Implement `Function.prototype.bind`

```javascript
Function.prototype.myBind = function (context, ...outerArgs) {
  const fn = this;

  return function (...innerArgs) {
    return fn.apply(context, [...outerArgs, ...innerArgs]);
  };
};

// Test
function greet(greeting, punctuation) {
  return `${greeting}, ${this.name}${punctuation}`;
}

const boundGreet = greet.myBind({ name: "Alice" }, "Hello");
console.log(boundGreet("!")); // "Hello, Alice!"
```

---

### Question 19: What is the output?

```javascript
const arr = [10, 12, 15, 21];
for (var i = 0; i < arr.length; i++) {
  setTimeout(function () {
    console.log("Index: " + i + ", element: " + arr[i]);
  }, 1000);
}
```

**Answer**: All four print `"Index: 4, element: undefined"` because `var i` is function-scoped and equals `4` after the loop. `arr[4]` is `undefined`.

---

### Question 20: Explain and implement the Observer pattern.

```javascript
class EventEmitter {
  constructor() {
    this.events = {};
  }

  on(event, listener) {
    if (!this.events[event]) {
      this.events[event] = [];
    }
    this.events[event].push(listener);
    return this; // for chaining
  }

  off(event, listener) {
    if (!this.events[event]) return this;
    this.events[event] = this.events[event].filter((l) => l !== listener);
    return this;
  }

  emit(event, ...args) {
    if (!this.events[event]) return false;
    this.events[event].forEach((listener) => listener(...args));
    return true;
  }

  once(event, listener) {
    const wrapper = (...args) => {
      listener(...args);
      this.off(event, wrapper);
    };
    this.on(event, wrapper);
    return this;
  }
}

// Usage
const emitter = new EventEmitter();
const handler = (data) => console.log("Received:", data);
emitter.on("message", handler);
emitter.emit("message", "hello"); // "Received: hello"
emitter.off("message", handler);
emitter.emit("message", "world"); // nothing
```

---

### Question 21: What is the output?

```javascript
console.log(0.1 + 0.2 === 0.3);
console.log(0.1 + 0.2);
```

**Answer**: `false`, `0.30000000000000004`

IEEE 754 floating-point arithmetic cannot precisely represent some decimals. Fix: compare with a tolerance (`Math.abs(a - b) < Number.EPSILON`) or use integer arithmetic (work in cents, not dollars).

---

### Question 22: Implement `Promise.race`

```javascript
function promiseRace(promises) {
  return new Promise((resolve, reject) => {
    promises.forEach((promise) => {
      Promise.resolve(promise).then(resolve).catch(reject);
    });
  });
}
```

---

### Question 23: Implement `Promise.allSettled`

```javascript
function promiseAllSettled(promises) {
  return Promise.all(
    promises.map((promise) =>
      Promise.resolve(promise)
        .then((value) => ({ status: "fulfilled", value }))
        .catch((reason) => ({ status: "rejected", reason }))
    )
  );
}
```

---

### Question 24: What is a WeakRef and when would you use it?

```javascript
// WeakRef holds a weak reference to an object.
// If the object has no other references, it CAN be garbage collected.

class Cache {
  constructor() {
    this.cache = new Map();
  }

  set(key, value) {
    this.cache.set(key, new WeakRef(value));
  }

  get(key) {
    const ref = this.cache.get(key);
    if (!ref) return undefined;
    const value = ref.deref();
    if (value === undefined) {
      this.cache.delete(key); // Object was garbage collected
    }
    return value;
  }
}

// Use case: caching large objects (images, DOM nodes) without preventing GC.
```

---

### Question 25: What is the output?

```javascript
const obj = {
  a: 1,
  b: 2,
  getA() {
    return this.a;
  },
  getB: () => this.b,
};

console.log(obj.getA());
console.log(obj.getB());

const { getA, getB } = obj;
console.log(getA());
console.log(getB());
```

**Answer**:
```
1           // getA: this = obj
undefined   // getB: arrow fn, this = outer scope (not obj)
undefined   // getA destructured: this = global/undefined
undefined   // getB: still outer scope
```

---

### Question 26: Explain `Object.create(null)` vs `{}`.

```javascript
const regular = {};
console.log(regular.toString);       // function toString() { ... }
console.log(regular.hasOwnProperty); // function hasOwnProperty() { ... }
// regular inherits from Object.prototype

const bare = Object.create(null);
console.log(bare.toString);       // undefined
console.log(bare.hasOwnProperty); // undefined
// bare has NO prototype -- a truly empty object

// Use case: safe dictionaries (no prototype pollution)
const dict = Object.create(null);
dict["__proto__"] = "value"; // safe -- __proto__ is just a regular property
dict["constructor"] = "value"; // safe -- no inherited constructor
```

---

### Question 27: What is the output?

```javascript
let a = { n: 1 };
let b = a;
a.x = a = { n: 2 };

console.log(a.x);
console.log(b.x);
```

**Answer**: `undefined`, `{ n: 2 }`

Explanation:
1. `a` and `b` both point to `{ n: 1 }`.
2. `a.x = a = { n: 2 }` -- The left side `a.x` is resolved first (on the original object `{ n: 1 }`).
3. Assignment is right-to-left: `a = { n: 2 }` (now `a` points to new object), then `(original object).x = { n: 2 }`.
4. `a.x`: `a` is `{ n: 2 }` which has no `.x` -> `undefined`.
5. `b.x`: `b` is `{ n: 1, x: { n: 2 } }` -> `{ n: 2 }`.

---

### Question 28: Implement `Array.prototype.reduce`

```javascript
Array.prototype.myReduce = function (callback, initialValue) {
  let accumulator;
  let startIndex;

  if (initialValue !== undefined) {
    accumulator = initialValue;
    startIndex = 0;
  } else {
    if (this.length === 0) {
      throw new TypeError("Reduce of empty array with no initial value");
    }
    accumulator = this[0];
    startIndex = 1;
  }

  for (let i = startIndex; i < this.length; i++) {
    accumulator = callback(accumulator, this[i], i, this);
  }

  return accumulator;
};

// Test
console.log([1, 2, 3, 4].myReduce((acc, val) => acc + val, 0)); // 10
console.log([1, 2, 3, 4].myReduce((acc, val) => acc + val));     // 10
```

---

### Question 29: What is the output?

```javascript
const person = { name: "Alice" };
Object.defineProperty(person, "age", {
  value: 30,
  writable: false,
  enumerable: false,
  configurable: false,
});

console.log(person.age);              // 30
person.age = 31;                       // silently fails (strict mode: TypeError)
console.log(person.age);              // 30
console.log(Object.keys(person));     // ["name"] -- age is non-enumerable
console.log(JSON.stringify(person));  // '{"name":"Alice"}' -- age is excluded
```

---

### Question 30: Implement `instanceof` manually.

```javascript
function myInstanceOf(obj, Constructor) {
  let proto = Object.getPrototypeOf(obj);

  while (proto !== null) {
    if (proto === Constructor.prototype) {
      return true;
    }
    proto = Object.getPrototypeOf(proto);
  }

  return false;
}

// Test
class Animal {}
class Dog extends Animal {}
const rex = new Dog();

console.log(myInstanceOf(rex, Dog));    // true
console.log(myInstanceOf(rex, Animal)); // true
console.log(myInstanceOf(rex, Array));  // false
```

---

### Question 31: What is the output?

```javascript
const a = [1, 2, 3];
const b = [1, 2, 3];
const c = a;

console.log(a == b);   // false (different references)
console.log(a === b);  // false (different references)
console.log(a == c);   // true (same reference)
console.log(a === c);  // true (same reference)
```

---

### Question 32: Implement `new` keyword behavior.

```javascript
function myNew(Constructor, ...args) {
  // 1. Create a new object with the constructor's prototype
  const obj = Object.create(Constructor.prototype);

  // 2. Call the constructor with the new object as 'this'
  const result = Constructor.apply(obj, args);

  // 3. If the constructor returns an object, use that; otherwise use obj
  return result instanceof Object ? result : obj;
}

// Test
function Person(name) {
  this.name = name;
}
Person.prototype.greet = function () {
  return `Hi, I'm ${this.name}`;
};

const alice = myNew(Person, "Alice");
console.log(alice.name);    // "Alice"
console.log(alice.greet()); // "Hi, I'm Alice"
console.log(alice instanceof Person); // true
```

---

### Question 33: What is the output?

```javascript
function Foo() {
  getName = function () { console.log(1); };
  return this;
}
Foo.getName = function () { console.log(2); };
Foo.prototype.getName = function () { console.log(3); };
var getName = function () { console.log(4); };
function getName() { console.log(5); }

Foo.getName();           // ?
getName();               // ?
Foo().getName();         // ?
getName();               // ?
new Foo.getName();       // ?
new Foo().getName();     // ?
```

**Answer**:
```
2  // Static method on Foo
4  // var getName expression overwrites hoisted function declaration
1  // Foo() sets global getName to log 1, returns window, window.getName() logs 1
1  // Global getName was changed by Foo()
2  // new (Foo.getName)() -- calls Foo.getName as constructor
3  // (new Foo()).getName() -- instance doesn't have getName, finds it on prototype
```

---

### Question 34: Explain the difference between `call`, `apply`, and `bind`.

```javascript
function greet(greeting, punctuation) {
  return `${greeting}, ${this.name}${punctuation}`;
}

const person = { name: "Alice" };

// call: invoke immediately, arguments individually
greet.call(person, "Hello", "!");     // "Hello, Alice!"

// apply: invoke immediately, arguments as array
greet.apply(person, ["Hello", "!"]); // "Hello, Alice!"

// bind: returns new function, does NOT invoke
const bound = greet.bind(person, "Hi");
bound(".");                           // "Hi, Alice."

// Key differences:
// - call/apply execute immediately; bind returns a new function
// - call takes args individually; apply takes args as an array
// - bind can be used for partial application
// - A bound function's 'this' cannot be changed (even with call/apply)
```

---

## 6. Coding Challenges

### Challenge 1: Implement a deep clone function

```javascript
function deepClone(value, seen = new WeakMap()) {
  // Primitives and null
  if (value === null || typeof value !== "object") {
    return value;
  }

  // Handle circular references
  if (seen.has(value)) {
    return seen.get(value);
  }

  // Date
  if (value instanceof Date) {
    return new Date(value.getTime());
  }

  // RegExp
  if (value instanceof RegExp) {
    return new RegExp(value.source, value.flags);
  }

  // Map
  if (value instanceof Map) {
    const clone = new Map();
    seen.set(value, clone);
    value.forEach((v, k) => {
      clone.set(deepClone(k, seen), deepClone(v, seen));
    });
    return clone;
  }

  // Set
  if (value instanceof Set) {
    const clone = new Set();
    seen.set(value, clone);
    value.forEach((v) => {
      clone.add(deepClone(v, seen));
    });
    return clone;
  }

  // Array or Object
  const clone = Array.isArray(value) ? [] : {};
  seen.set(value, clone);

  for (const key of Reflect.ownKeys(value)) {
    clone[key] = deepClone(value[key], seen);
  }

  return clone;
}

// Test
const original = {
  name: "test",
  date: new Date(),
  nested: { arr: [1, 2, { a: 3 }] },
  regex: /hello/gi,
  map: new Map([["key", "value"]]),
  set: new Set([1, 2, 3]),
};
original.self = original; // circular reference

const cloned = deepClone(original);
console.log(cloned.nested.arr[2].a); // 3
console.log(cloned.self === cloned); // true (circular ref preserved)
console.log(cloned !== original);    // true (different object)
console.log(cloned.date instanceof Date); // true
```

---

### Challenge 2: Implement `Array.prototype.flat` with configurable depth

```javascript
function flattenToDepth(arr, depth = 1) {
  if (depth < 1) return arr.slice();

  return arr.reduce((acc, item) => {
    if (Array.isArray(item)) {
      return acc.concat(flattenToDepth(item, depth - 1));
    }
    return acc.concat(item);
  }, []);
}

// Tests
console.log(flattenToDepth([1, [2, [3, [4]]]], 1));        // [1, 2, [3, [4]]]
console.log(flattenToDepth([1, [2, [3, [4]]]], 2));        // [1, 2, 3, [4]]
console.log(flattenToDepth([1, [2, [3, [4]]]], Infinity)); // [1, 2, 3, 4]
```

---

### Challenge 3: Implement a pipe/compose function

```javascript
// pipe: left to right
function pipe(...fns) {
  return function (value) {
    return fns.reduce((acc, fn) => fn(acc), value);
  };
}

// compose: right to left
function compose(...fns) {
  return function (value) {
    return fns.reduceRight((acc, fn) => fn(acc), value);
  };
}

// Test
const add10 = (x) => x + 10;
const multiply2 = (x) => x * 2;
const subtract5 = (x) => x - 5;

const piped = pipe(add10, multiply2, subtract5);
console.log(piped(5)); // ((5 + 10) * 2) - 5 = 25

const composed = compose(subtract5, multiply2, add10);
console.log(composed(5)); // ((5 + 10) * 2) - 5 = 25 (same result, reverse order)
```

---

### Challenge 4: Implement a retry function with exponential backoff

```javascript
async function retry(fn, { retries = 3, delay = 1000, factor = 2 } = {}) {
  let lastError;

  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      return await fn();
    } catch (error) {
      lastError = error;
      if (attempt < retries) {
        const waitTime = delay * Math.pow(factor, attempt);
        console.log(`Attempt ${attempt + 1} failed. Retrying in ${waitTime}ms...`);
        await new Promise((resolve) => setTimeout(resolve, waitTime));
      }
    }
  }

  throw lastError;
}

// Usage
async function unreliableApi() {
  if (Math.random() < 0.7) throw new Error("Server error");
  return { data: "success" };
}

retry(unreliableApi, { retries: 5, delay: 500, factor: 2 })
  .then(console.log)
  .catch((err) => console.error("All retries failed:", err.message));
```

---

### Challenge 5: Implement an LRU Cache

```javascript
class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.cache = new Map(); // Map preserves insertion order
  }

  get(key) {
    if (!this.cache.has(key)) return -1;

    // Move to end (most recently used)
    const value = this.cache.get(key);
    this.cache.delete(key);
    this.cache.set(key, value);
    return value;
  }

  put(key, value) {
    if (this.cache.has(key)) {
      this.cache.delete(key); // Remove old position
    } else if (this.cache.size >= this.capacity) {
      // Evict least recently used (first item in Map)
      const lruKey = this.cache.keys().next().value;
      this.cache.delete(lruKey);
    }

    this.cache.set(key, value);
  }
}

// Test
const cache = new LRUCache(3);
cache.put("a", 1);
cache.put("b", 2);
cache.put("c", 3);
console.log(cache.get("a")); // 1 (moves "a" to most recent)
cache.put("d", 4);           // evicts "b" (least recently used)
console.log(cache.get("b")); // -1 (evicted)
console.log(cache.get("c")); // 3
console.log(cache.get("d")); // 4
```

---

### Challenge 6: Implement a pub/sub (publish/subscribe) system

```javascript
class PubSub {
  constructor() {
    this.subscribers = {};
  }

  subscribe(topic, callback) {
    if (!this.subscribers[topic]) {
      this.subscribers[topic] = [];
    }
    this.subscribers[topic].push(callback);

    // Return unsubscribe function
    return () => {
      this.subscribers[topic] = this.subscribers[topic].filter(
        (cb) => cb !== callback
      );
    };
  }

  publish(topic, data) {
    if (!this.subscribers[topic]) return;
    this.subscribers[topic].forEach((callback) => {
      try {
        callback(data);
      } catch (error) {
        console.error(`Error in subscriber for ${topic}:`, error);
      }
    });
  }
}

// Test
const bus = new PubSub();

const unsubscribe = bus.subscribe("user:login", (user) => {
  console.log(`${user.name} logged in`);
});

bus.subscribe("user:login", (user) => {
  console.log(`Send analytics for ${user.name}`);
});

bus.publish("user:login", { name: "Alice" });
// "Alice logged in"
// "Send analytics for Alice"

unsubscribe();
bus.publish("user:login", { name: "Bob" });
// "Send analytics for Bob" (first subscriber removed)
```

---

### Challenge 7: Implement a function to convert a nested object to a flat object and vice versa

```javascript
// Flatten: { a: { b: { c: 1 } } } -> { "a.b.c": 1 }
function flattenObject(obj, prefix = "", result = {}) {
  for (const key of Object.keys(obj)) {
    const newKey = prefix ? `${prefix}.${key}` : key;

    if (
      typeof obj[key] === "object" &&
      obj[key] !== null &&
      !Array.isArray(obj[key])
    ) {
      flattenObject(obj[key], newKey, result);
    } else {
      result[newKey] = obj[key];
    }
  }

  return result;
}

// Unflatten: { "a.b.c": 1 } -> { a: { b: { c: 1 } } }
function unflattenObject(obj) {
  const result = {};

  for (const key of Object.keys(obj)) {
    const keys = key.split(".");
    let current = result;

    for (let i = 0; i < keys.length - 1; i++) {
      if (!current[keys[i]]) {
        current[keys[i]] = {};
      }
      current = current[keys[i]];
    }

    current[keys[keys.length - 1]] = obj[key];
  }

  return result;
}

// Test
const nested = {
  a: { b: { c: 1, d: 2 }, e: 3 },
  f: 4,
};

const flat = flattenObject(nested);
console.log(flat);
// { "a.b.c": 1, "a.b.d": 2, "a.e": 3, "f": 4 }

const unflat = unflattenObject(flat);
console.log(JSON.stringify(unflat));
// {"a":{"b":{"c":1,"d":2},"e":3},"f":4}
```

---

### Challenge 8: Implement `Promise.any`

```javascript
function promiseAny(promises) {
  return new Promise((resolve, reject) => {
    const errors = [];
    let rejectedCount = 0;
    const total = promises.length;

    if (total === 0) {
      reject(new AggregateError([], "All promises were rejected"));
      return;
    }

    promises.forEach((promise, index) => {
      Promise.resolve(promise).then(resolve).catch((error) => {
        errors[index] = error;
        rejectedCount++;
        if (rejectedCount === total) {
          reject(new AggregateError(errors, "All promises were rejected"));
        }
      });
    });
  });
}

// Test
promiseAny([
  Promise.reject("err1"),
  new Promise((res) => setTimeout(() => res("success"), 100)),
  Promise.reject("err2"),
]).then(console.log); // "success"
```

---

### Challenge 9: Implement a simple async task queue with concurrency limit

```javascript
class TaskQueue {
  constructor(concurrency = 1) {
    this.concurrency = concurrency;
    this.running = 0;
    this.queue = [];
  }

  add(task) {
    return new Promise((resolve, reject) => {
      this.queue.push({ task, resolve, reject });
      this.run();
    });
  }

  run() {
    while (this.running < this.concurrency && this.queue.length > 0) {
      const { task, resolve, reject } = this.queue.shift();
      this.running++;

      task()
        .then(resolve)
        .catch(reject)
        .finally(() => {
          this.running--;
          this.run(); // Process next task
        });
    }
  }
}

// Test: limit to 2 concurrent tasks
const queue = new TaskQueue(2);

function createTask(name, duration) {
  return () =>
    new Promise((resolve) => {
      console.log(`${name} started`);
      setTimeout(() => {
        console.log(`${name} finished`);
        resolve(name);
      }, duration);
    });
}

queue.add(createTask("Task 1", 1000));
queue.add(createTask("Task 2", 500));
queue.add(createTask("Task 3", 800));
queue.add(createTask("Task 4", 300));

// Output:
// Task 1 started    (concurrent slot 1)
// Task 2 started    (concurrent slot 2)
// Task 2 finished   (500ms)
// Task 3 started    (slot freed)
// Task 3 finished   (800ms from its start)
// Task 4 started    (slot freed)
// Task 1 finished   (1000ms from its start)
// Task 4 finished   (300ms from its start)
```

---

### Challenge 10: Implement `JSON.stringify` (simplified)

```javascript
function myStringify(value) {
  // null
  if (value === null) return "null";

  // undefined, functions, symbols -> undefined (omitted in objects)
  if (value === undefined || typeof value === "function" || typeof value === "symbol") {
    return undefined;
  }

  // boolean
  if (typeof value === "boolean") return String(value);

  // number
  if (typeof value === "number") {
    if (!isFinite(value)) return "null"; // Infinity, -Infinity, NaN -> "null"
    return String(value);
  }

  // string
  if (typeof value === "string") {
    return `"${value.replace(/\\/g, "\\\\").replace(/"/g, '\\"').replace(/\n/g, "\\n")}"`;
  }

  // array
  if (Array.isArray(value)) {
    const items = value.map((item) => {
      const result = myStringify(item);
      return result === undefined ? "null" : result;
    });
    return `[${items.join(",")}]`;
  }

  // object
  if (typeof value === "object") {
    // Check for toJSON method
    if (typeof value.toJSON === "function") {
      return myStringify(value.toJSON());
    }

    const pairs = [];
    for (const key of Object.keys(value)) {
      const stringified = myStringify(value[key]);
      if (stringified !== undefined) {
        pairs.push(`"${key}":${stringified}`);
      }
    }
    return `{${pairs.join(",")}}`;
  }

  return undefined;
}

// Tests
console.log(myStringify({ a: 1, b: "hello", c: true }));
// '{"a":1,"b":"hello","c":true}'

console.log(myStringify([1, "two", null, undefined]));
// '[1,"two",null,null]'

console.log(myStringify({ fn: () => {}, undef: undefined, ok: "yes" }));
// '{"ok":"yes"}'
```

---

### Challenge 11: Implement `Array.prototype.map` from scratch

```javascript
Array.prototype.myMap = function (callback, thisArg) {
  if (typeof callback !== "function") {
    throw new TypeError(callback + " is not a function");
  }

  const result = new Array(this.length);

  for (let i = 0; i < this.length; i++) {
    if (i in this) {
      // Handle sparse arrays
      result[i] = callback.call(thisArg, this[i], i, this);
    }
  }

  return result;
};

// Test
console.log([1, 2, 3].myMap((x) => x * 2)); // [2, 4, 6]
console.log([1, , 3].myMap((x) => x * 2));   // [2, empty, 6]
```

---

### Challenge 12: Implement a function that determines if two values are deeply equal

```javascript
function deepEqual(a, b) {
  // Strict equality (handles primitives, same reference, NaN)
  if (a === b) return true;

  // Handle NaN
  if (Number.isNaN(a) && Number.isNaN(b)) return true;

  // If either is null/undefined or not an object
  if (a === null || b === null) return false;
  if (typeof a !== "object" || typeof b !== "object") return false;

  // Date comparison
  if (a instanceof Date && b instanceof Date) {
    return a.getTime() === b.getTime();
  }

  // RegExp comparison
  if (a instanceof RegExp && b instanceof RegExp) {
    return a.toString() === b.toString();
  }

  // Array vs non-array mismatch
  if (Array.isArray(a) !== Array.isArray(b)) return false;

  // Compare keys
  const keysA = Object.keys(a);
  const keysB = Object.keys(b);

  if (keysA.length !== keysB.length) return false;

  return keysA.every((key) => {
    return Object.prototype.hasOwnProperty.call(b, key) && deepEqual(a[key], b[key]);
  });
}

// Tests
console.log(deepEqual({ a: 1, b: { c: 2 } }, { a: 1, b: { c: 2 } })); // true
console.log(deepEqual([1, [2, 3]], [1, [2, 3]]));                       // true
console.log(deepEqual({ a: 1 }, { a: "1" }));                           // false
console.log(deepEqual(NaN, NaN));                                        // true
console.log(deepEqual(new Date("2024-01-01"), new Date("2024-01-01"))); // true
```

---

## Quick Reference: Key Differences Cheat Sheet

| Concept | Key Point |
|---|---|
| `==` vs `===` | `==` coerces types, `===` does not |
| `null` vs `undefined` | `null` is intentional absence, `undefined` is uninitialized |
| Arrow fn vs regular fn | Arrow fn has no own `this`, `arguments`, `super`, or `new.target` |
| `map` vs `forEach` | `map` returns a new array, `forEach` returns `undefined` |
| `slice` vs `splice` | `slice` is immutable (returns new array), `splice` mutates |
| `Object.freeze` vs `seal` | `freeze` prevents all changes, `seal` allows modification only |
| `Map` vs Object | `Map` allows any key type, has `.size`, maintains insertion order |
| `WeakMap` vs `Map` | `WeakMap` keys must be objects, entries are garbage-collectible |
| `Promise.all` vs `allSettled` | `all` short-circuits on rejection, `allSettled` waits for all |
| `Promise.race` vs `any` | `race` settles on first result, `any` settles on first fulfillment |
| CommonJS vs ESM | CJS is sync/runtime, ESM is async/static/tree-shakeable |
| Debounce vs Throttle | Debounce waits for inactivity, Throttle limits rate |

---

> **Tip for interviews**: Do not just memorize answers. Understand the **why** behind each concept. Interviewers value candidates who can explain the reasoning and trade-offs, not just recite definitions.
