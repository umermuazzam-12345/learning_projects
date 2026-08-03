# Chapter 2: React.js - Comprehensive MERN Stack Interview Prep

> For developers with 2+ years of experience. Covers fundamentals through advanced patterns with code examples and 30+ interview questions.

---

## Table of Contents

1. [React Fundamentals](#1-react-fundamentals)
2. [React Hooks Deep Dive](#2-react-hooks-deep-dive)
3. [State Management](#3-state-management)
4. [Performance Optimization](#4-performance-optimization)
5. [Advanced Patterns](#5-advanced-patterns)
6. [React Router](#6-react-router)
7. [Testing](#7-testing)
8. [Common Interview Questions](#8-common-interview-questions-30)
9. [Coding Challenges](#9-coding-challenges)

---

## 1. React Fundamentals

### 1.1 Virtual DOM and Reconciliation Algorithm

The **Virtual DOM** is a lightweight JavaScript object representation of the real DOM. When state changes occur, React creates a new Virtual DOM tree and compares it with the previous one through a process called **reconciliation** (also known as "diffing").

**How it works:**

1. State or props change triggers a re-render.
2. React creates a new Virtual DOM tree.
3. React diffs the new tree against the previous tree.
4. React calculates the minimum set of changes needed.
5. React batches and applies those changes to the real DOM.

**Reconciliation Algorithm Rules:**

- **Different element types** produce different trees. React will tear down the old tree and build a new one from scratch.
- **Same element types** keep the same DOM node and only update changed attributes.
- **Lists use keys** to match children efficiently across renders.

```jsx
// When this changes from <div> to <span>, React destroys the entire subtree
// Old
<div>
  <Counter />
</div>

// New - Counter component is unmounted and remounted (state lost)
<span>
  <Counter />
</span>
```

```jsx
// Same type - React only updates the className attribute
// Old
<div className="before" title="stuff" />

// New - only className is updated in the real DOM
<div className="after" title="stuff" />
```

**Key interview point:** The Virtual DOM is NOT faster than the real DOM. It provides a declarative API while being "fast enough." Direct DOM manipulation can be faster for targeted updates, but React's approach scales better for complex UIs.

---

### 1.2 JSX and How It Works Under the Hood

JSX is syntactic sugar for `React.createElement()` calls. Babel (or similar transpilers) transform JSX into plain JavaScript before the browser executes it.

```jsx
// What you write (JSX)
const element = (
  <div className="greeting">
    <h1>Hello, {name}!</h1>
    <p>Welcome back.</p>
  </div>
);

// What the browser actually sees (after Babel transpilation)
// React 17+ with new JSX transform:
import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";

const element = _jsxs("div", {
  className: "greeting",
  children: [
    _jsx("h1", { children: ["Hello, ", name, "!"] }),
    _jsx("p", { children: "Welcome back." }),
  ],
});

// Classic transform (pre-React 17):
const element = React.createElement(
  "div",
  { className: "greeting" },
  React.createElement("h1", null, "Hello, ", name, "!"),
  React.createElement("p", null, "Welcome back.")
);
```

**JSX Rules:**

- Must return a single root element (or use Fragments `<>...</>`)
- Use `className` instead of `class`, `htmlFor` instead of `for`
- JavaScript expressions go inside `{}`
- All tags must be closed (`<img />`, `<br />`)
- Component names must start with a capital letter

```jsx
// Conditional rendering patterns in JSX
function Dashboard({ user, notifications }) {
  return (
    <div>
      {/* Short-circuit evaluation */}
      {user.isAdmin && <AdminPanel />}

      {/* Ternary operator */}
      {user.isLoggedIn ? <Profile /> : <Login />}

      {/* IIFE for complex logic */}
      {(() => {
        if (notifications.length === 0) return <p>No notifications</p>;
        if (notifications.length < 5) return <NotificationList items={notifications} />;
        return <NotificationSummary count={notifications.length} />;
      })()}
    </div>
  );
}
```

---

### 1.3 Component Lifecycle (Class and Functional)

#### Class Component Lifecycle

```
Mounting:        constructor() -> getDerivedStateFromProps() -> render() -> componentDidMount()
Updating:        getDerivedStateFromProps() -> shouldComponentUpdate() -> render() -> getSnapshotBeforeUpdate() -> componentDidUpdate()
Unmounting:      componentWillUnmount()
Error Handling:  getDerivedStateFromError() -> componentDidCatch()
```

```jsx
class UserProfile extends React.Component {
  constructor(props) {
    super(props);
    this.state = { user: null, loading: true };
  }

  componentDidMount() {
    // Runs once after first render - API calls, subscriptions, DOM manipulation
    this.fetchUser(this.props.userId);
  }

  componentDidUpdate(prevProps, prevState) {
    // Runs after every re-render (not the first)
    if (prevProps.userId !== this.props.userId) {
      this.fetchUser(this.props.userId);
    }
  }

  componentWillUnmount() {
    // Cleanup - unsubscribe, cancel timers, cancel network requests
    this.abortController?.abort();
  }

  shouldComponentUpdate(nextProps, nextState) {
    // Return false to skip re-render (performance optimization)
    return nextProps.userId !== this.props.userId || nextState.user !== this.state.user;
  }

  async fetchUser(userId) {
    this.abortController = new AbortController();
    try {
      const res = await fetch(`/api/users/${userId}`, {
        signal: this.abortController.signal,
      });
      const user = await res.json();
      this.setState({ user, loading: false });
    } catch (err) {
      if (err.name !== "AbortError") {
        this.setState({ loading: false, error: err.message });
      }
    }
  }

  render() {
    const { user, loading } = this.state;
    if (loading) return <Spinner />;
    return <div>{user?.name}</div>;
  }
}
```

#### Functional Component Lifecycle (with Hooks)

```jsx
function UserProfile({ userId }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // componentDidMount + componentDidUpdate + componentWillUnmount combined
  useEffect(() => {
    const abortController = new AbortController();

    async function fetchUser() {
      setLoading(true);
      try {
        const res = await fetch(`/api/users/${userId}`, {
          signal: abortController.signal,
        });
        const data = await res.json();
        setUser(data);
      } catch (err) {
        if (err.name !== "AbortError") console.error(err);
      } finally {
        setLoading(false);
      }
    }

    fetchUser();

    // Cleanup function = componentWillUnmount
    return () => abortController.abort();
  }, [userId]); // Dependency array = componentDidUpdate comparison

  if (loading) return <Spinner />;
  return <div>{user?.name}</div>;
}
```

**Lifecycle equivalence table:**

| Class Method              | Hook Equivalent                             |
| ------------------------- | ------------------------------------------- |
| `componentDidMount`       | `useEffect(() => {}, [])`                   |
| `componentDidUpdate`      | `useEffect(() => {}, [deps])`               |
| `componentWillUnmount`    | `useEffect(() => { return () => {} }, [])` |
| `shouldComponentUpdate`   | `React.memo(Component)`                     |
| `getDerivedStateFromProps`| Compute during render or `useMemo`          |

---

### 1.4 Props vs State

| Feature      | Props                        | State                          |
| ------------ | ---------------------------- | ------------------------------ |
| Ownership    | Passed from parent           | Owned by component             |
| Mutability   | Read-only (immutable)        | Mutable via setState/setter    |
| Purpose      | Configure child components   | Track changing data            |
| Trigger re-render | When parent re-renders  | When updated via setter        |

```jsx
// Props: data flows DOWN (parent to child)
function ParentComponent() {
  const [count, setCount] = useState(0);

  return (
    <ChildComponent
      count={count}               // state passed as prop
      onIncrement={() => setCount(c => c + 1)}  // callback prop
    />
  );
}

// State: managed internally
function ChildComponent({ count, onIncrement }) {
  const [localInput, setLocalInput] = useState(""); // local state

  return (
    <div>
      <p>Count from parent: {count}</p>
      <button onClick={onIncrement}>Increment Parent Count</button>
      <input
        value={localInput}
        onChange={(e) => setLocalInput(e.target.value)}
      />
    </div>
  );
}
```

**Key principle: "Lift state up"** -- When two sibling components need to share state, move it to their closest common ancestor.

---

### 1.5 Controlled vs Uncontrolled Components

**Controlled Component:** React state is the single source of truth for the input value. Every keystroke triggers a state update.

```jsx
function ControlledForm() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState({});

  const validate = (name, value) => {
    if (name === "email" && !value.includes("@")) {
      return "Invalid email";
    }
    if (name === "password" && value.length < 8) {
      return "Password must be at least 8 characters";
    }
    return "";
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    if (name === "email") setEmail(value);
    if (name === "password") setPassword(value);

    // Real-time validation
    setErrors((prev) => ({ ...prev, [name]: validate(name, value) }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    console.log({ email, password });
  };

  return (
    <form onSubmit={handleSubmit}>
      <input name="email" value={email} onChange={handleChange} />
      {errors.email && <span className="error">{errors.email}</span>}

      <input name="password" type="password" value={password} onChange={handleChange} />
      {errors.password && <span className="error">{errors.password}</span>}

      <button type="submit">Submit</button>
    </form>
  );
}
```

**Uncontrolled Component:** The DOM itself holds the current value. You read it when needed using a ref.

```jsx
function UncontrolledForm() {
  const emailRef = useRef(null);
  const passwordRef = useRef(null);
  const fileRef = useRef(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    console.log({
      email: emailRef.current.value,
      password: passwordRef.current.value,
      file: fileRef.current.files[0],
    });
  };

  return (
    <form onSubmit={handleSubmit}>
      <input ref={emailRef} name="email" defaultValue="" />
      <input ref={passwordRef} name="password" type="password" />
      <input ref={fileRef} type="file" /> {/* File inputs are ALWAYS uncontrolled */}
      <button type="submit">Submit</button>
    </form>
  );
}
```

**When to use which:**

| Use Controlled When                  | Use Uncontrolled When          |
| ------------------------------------ | ------------------------------ |
| Real-time validation                 | Simple forms with no validation|
| Conditional disabling of submit      | File inputs                    |
| Enforcing input format               | Integrating with non-React code|
| Dynamic inputs                       | One-time value reads on submit |

---

### 1.6 Keys in React and Why They Matter

Keys help React identify which items in a list have changed, been added, or removed. They enable efficient reconciliation.

```jsx
// BAD: Using index as key - causes bugs with reordering, insertion, deletion
function TodoList({ todos }) {
  return (
    <ul>
      {todos.map((todo, index) => (
        <li key={index}> {/* DO NOT do this if list can change */}
          <input type="checkbox" checked={todo.done} />
          {todo.text}
        </li>
      ))}
    </ul>
  );
}

// GOOD: Using stable unique ID
function TodoList({ todos }) {
  return (
    <ul>
      {todos.map((todo) => (
        <li key={todo.id}> {/* Unique, stable identifier */}
          <input type="checkbox" checked={todo.done} />
          {todo.text}
        </li>
      ))}
    </ul>
  );
}
```

**Why index as key is dangerous:**

```jsx
// Imagine this list: [{id:1, text:"A"}, {id:2, text:"B"}, {id:3, text:"C"}]
// User checks checkbox on "B" (index 1)
// Then we delete "A" from the beginning
// New list: [{id:2, text:"B"}, {id:3, text:"C"}]
//
// With key={index}:
//   index 0 was "A" -> now "B", but React thinks it is the SAME element -> checkbox state sticks to index 0 ("B" now unchecked, "C" wrongly checked)
//
// With key={todo.id}:
//   React knows id:1 was removed, id:2 and id:3 remain -> correct checkbox state
```

**Key rules:**
- Must be unique among siblings (not globally)
- Must be stable (do not use `Math.random()`)
- Index is acceptable ONLY for static lists that never reorder

**Using key to force remount:**

```jsx
// Changing the key forces React to destroy and remount the component
// This resets all internal state
function UserEditor({ userId }) {
  // When userId changes, the entire form resets
  return <EditForm key={userId} userId={userId} />;
}
```

---

### 1.7 React Fiber Architecture

**React Fiber** (introduced in React 16) is a complete rewrite of the reconciliation engine. It enables:

1. **Incremental rendering** - ability to split rendering work into chunks and spread it over multiple frames.
2. **Prioritization** - ability to assign priority to different types of updates.
3. **Pausing and resuming** - ability to pause work and come back to it later.
4. **Aborting** - ability to abort work if it is no longer needed.

**How Fiber works:**

Each React element gets a corresponding Fiber node. A Fiber is a JavaScript object that contains information about a component, its input (props), and its output (rendered elements).

```
// Fiber node structure (simplified)
{
  type: FunctionComponent | ClassComponent | 'div' | 'span' | ...,
  key: string | null,
  stateNode: DOM node | component instance,
  child: Fiber | null,       // first child
  sibling: Fiber | null,     // next sibling
  return: Fiber | null,      // parent
  pendingProps: object,
  memoizedProps: object,
  memoizedState: object,
  updateQueue: queue of state updates,
  effectTag: PLACEMENT | UPDATE | DELETION,
  alternate: Fiber | null,   // the "work in progress" counterpart
}
```

**Two-phase rendering:**

1. **Render phase (interruptible):** React walks the fiber tree, creates a "work in progress" tree, determines what changes are needed. This phase can be paused and resumed.
2. **Commit phase (synchronous):** React applies all changes to the DOM in one go. This cannot be interrupted.

**Priority levels (Lanes model in React 18+):**

- **Sync (highest):** User input like clicks, key presses
- **Continuous:** Hover, scroll events
- **Default:** Data fetching, network responses
- **Transition:** `startTransition()` updates
- **Idle (lowest):** offscreen work

```jsx
import { useTransition, startTransition } from "react";

function SearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [isPending, startTransition] = useTransition();

  function handleChange(e) {
    // High priority - update the input immediately
    setQuery(e.target.value);

    // Low priority - can be interrupted if user types again
    startTransition(() => {
      setResults(filterLargeDataset(e.target.value));
    });
  }

  return (
    <div>
      <input value={query} onChange={handleChange} />
      {isPending && <Spinner />}
      <ResultList results={results} />
    </div>
  );
}
```

---

## 2. React Hooks Deep Dive

### 2.1 Built-in Hooks

#### useState

```jsx
function Counter() {
  // Basic usage
  const [count, setCount] = useState(0);

  // Lazy initialization - expensive computation runs only on first render
  const [data, setData] = useState(() => {
    return JSON.parse(localStorage.getItem("savedData")) || [];
  });

  // IMPORTANT: Use functional updates when new state depends on previous state
  const increment = () => setCount((prev) => prev + 1);
  const decrement = () => setCount((prev) => prev - 1);

  // WARNING: This is a common bug - batched updates will not work as expected
  const incrementThree = () => {
    // All three read the same stale 'count' value
    setCount(count + 1); // count = 0 -> sets to 1
    setCount(count + 1); // count = 0 -> sets to 1
    setCount(count + 1); // count = 0 -> sets to 1
    // Result: count = 1, NOT 3

    // Fix: use functional update
    setCount((prev) => prev + 1); // 0 -> 1
    setCount((prev) => prev + 1); // 1 -> 2
    setCount((prev) => prev + 1); // 2 -> 3
    // Result: count = 3
  };

  return (
    <div>
      <p>{count}</p>
      <button onClick={increment}>+</button>
      <button onClick={decrement}>-</button>
    </div>
  );
}
```

**State with objects and arrays:**

```jsx
function UserForm() {
  const [user, setUser] = useState({
    name: "",
    email: "",
    address: { city: "", zip: "" },
  });

  // WRONG: Mutating state directly
  // user.name = "John"; // React won't detect this change

  // CORRECT: Create a new object
  const updateName = (name) => {
    setUser((prev) => ({ ...prev, name }));
  };

  // CORRECT: Nested update
  const updateCity = (city) => {
    setUser((prev) => ({
      ...prev,
      address: { ...prev.address, city },
    }));
  };

  // Arrays - always create new arrays
  const [items, setItems] = useState(["a", "b", "c"]);

  const addItem = (item) => setItems((prev) => [...prev, item]);
  const removeItem = (index) => setItems((prev) => prev.filter((_, i) => i !== index));
  const updateItem = (index, value) =>
    setItems((prev) => prev.map((item, i) => (i === index ? value : item)));

  return null; // render omitted for brevity
}
```

#### useEffect

```jsx
function DataFetcher({ resourceId }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  // Effect with cleanup and dependency
  useEffect(() => {
    let isCancelled = false;
    const controller = new AbortController();

    async function fetchData() {
      try {
        setError(null);
        const res = await fetch(`/api/resource/${resourceId}`, {
          signal: controller.signal,
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const json = await res.json();
        if (!isCancelled) setData(json);
      } catch (err) {
        if (!isCancelled && err.name !== "AbortError") {
          setError(err.message);
        }
      }
    }

    fetchData();

    // Cleanup runs before the next effect and on unmount
    return () => {
      isCancelled = true;
      controller.abort();
    };
  }, [resourceId]); // Only re-run when resourceId changes

  // Effect that runs on every render (no dependency array)
  useEffect(() => {
    document.title = data ? data.title : "Loading...";
  }); // Runs after EVERY render

  // Effect that runs only once on mount (empty dependency array)
  useEffect(() => {
    const handleResize = () => console.log(window.innerWidth);
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []); // Runs only once

  return null;
}
```

#### useContext

```jsx
// Step 1: Create the context
const ThemeContext = React.createContext({
  theme: "light",
  toggleTheme: () => {},
});

// Step 2: Create a provider component
function ThemeProvider({ children }) {
  const [theme, setTheme] = useState("light");

  const toggleTheme = useCallback(() => {
    setTheme((prev) => (prev === "light" ? "dark" : "light"));
  }, []);

  // Memoize the value to prevent unnecessary re-renders of consumers
  const value = useMemo(() => ({ theme, toggleTheme }), [theme, toggleTheme]);

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
}

// Step 3: Custom hook for consuming context (best practice)
function useTheme() {
  const context = useContext(ThemeContext);
  if (context === undefined) {
    throw new Error("useTheme must be used within a ThemeProvider");
  }
  return context;
}

// Step 4: Use it in any nested component
function ThemedButton() {
  const { theme, toggleTheme } = useTheme();

  return (
    <button
      onClick={toggleTheme}
      style={{
        background: theme === "light" ? "#fff" : "#333",
        color: theme === "light" ? "#333" : "#fff",
      }}
    >
      Toggle Theme (current: {theme})
    </button>
  );
}
```

#### useReducer

Best for complex state logic with multiple sub-values, or when next state depends on previous state.

```jsx
const initialState = {
  items: [],
  loading: false,
  error: null,
  filter: "all",
};

function todoReducer(state, action) {
  switch (action.type) {
    case "FETCH_START":
      return { ...state, loading: true, error: null };

    case "FETCH_SUCCESS":
      return { ...state, loading: false, items: action.payload };

    case "FETCH_ERROR":
      return { ...state, loading: false, error: action.payload };

    case "ADD_TODO":
      return { ...state, items: [...state.items, action.payload] };

    case "TOGGLE_TODO":
      return {
        ...state,
        items: state.items.map((item) =>
          item.id === action.payload
            ? { ...item, done: !item.done }
            : item
        ),
      };

    case "DELETE_TODO":
      return {
        ...state,
        items: state.items.filter((item) => item.id !== action.payload),
      };

    case "SET_FILTER":
      return { ...state, filter: action.payload };

    default:
      throw new Error(`Unknown action type: ${action.type}`);
  }
}

function TodoApp() {
  const [state, dispatch] = useReducer(todoReducer, initialState);
  const { items, loading, error, filter } = state;

  useEffect(() => {
    dispatch({ type: "FETCH_START" });
    fetch("/api/todos")
      .then((res) => res.json())
      .then((data) => dispatch({ type: "FETCH_SUCCESS", payload: data }))
      .catch((err) => dispatch({ type: "FETCH_ERROR", payload: err.message }));
  }, []);

  const filteredItems = useMemo(() => {
    if (filter === "done") return items.filter((i) => i.done);
    if (filter === "pending") return items.filter((i) => !i.done);
    return items;
  }, [items, filter]);

  return (
    <div>
      {loading && <Spinner />}
      {error && <p className="error">{error}</p>}
      {filteredItems.map((item) => (
        <TodoItem
          key={item.id}
          item={item}
          onToggle={() => dispatch({ type: "TOGGLE_TODO", payload: item.id })}
          onDelete={() => dispatch({ type: "DELETE_TODO", payload: item.id })}
        />
      ))}
    </div>
  );
}
```

#### useCallback and useMemo

```jsx
function ProductList({ products, category }) {
  // useMemo: memoize an EXPENSIVE COMPUTED VALUE
  // Only recalculates when products or category changes
  const filteredProducts = useMemo(() => {
    console.log("Filtering products..."); // runs only when deps change
    return products
      .filter((p) => p.category === category)
      .sort((a, b) => a.price - b.price);
  }, [products, category]);

  // useCallback: memoize a FUNCTION REFERENCE
  // Without this, a new function is created every render,
  // causing ProductItem to re-render even if nothing changed
  const handleAddToCart = useCallback((productId) => {
    console.log("Adding to cart:", productId);
    // cart logic here
  }, []); // No dependencies -> same function reference across renders

  const handleRemove = useCallback((productId) => {
    // If the callback depends on state, include it in deps
    dispatch({ type: "REMOVE_PRODUCT", payload: productId });
  }, [dispatch]);

  return (
    <div>
      {filteredProducts.map((product) => (
        <ProductItem
          key={product.id}
          product={product}
          onAddToCart={handleAddToCart}
        />
      ))}
    </div>
  );
}

// React.memo makes this component skip re-render if props haven't changed
const ProductItem = React.memo(function ProductItem({ product, onAddToCart }) {
  console.log("Rendering ProductItem:", product.name);
  return (
    <div>
      <h3>{product.name}</h3>
      <p>${product.price}</p>
      <button onClick={() => onAddToCart(product.id)}>Add to Cart</button>
    </div>
  );
});
```

**When to use:**
- `useMemo` -- expensive calculations, derived data, objects/arrays passed as props
- `useCallback` -- functions passed as props to memoized children, functions used in dependency arrays of other hooks
- Do NOT prematurely optimize. Profile first. Memoization has its own cost (memory + comparison overhead).

#### useRef

```jsx
function TimerComponent() {
  const [count, setCount] = useState(0);
  const intervalRef = useRef(null);       // Persist a mutable value across renders
  const inputRef = useRef(null);          // Reference a DOM element
  const prevCountRef = useRef(count);     // Track previous value

  // useRef does NOT trigger re-renders when .current changes
  useEffect(() => {
    prevCountRef.current = count;
  }, [count]);

  const startTimer = () => {
    if (intervalRef.current) return; // prevent multiple intervals
    intervalRef.current = setInterval(() => {
      setCount((c) => c + 1);
    }, 1000);
  };

  const stopTimer = () => {
    clearInterval(intervalRef.current);
    intervalRef.current = null;
  };

  const focusInput = () => {
    inputRef.current.focus();
    inputRef.current.select();
  };

  useEffect(() => {
    return () => clearInterval(intervalRef.current); // cleanup on unmount
  }, []);

  return (
    <div>
      <p>Current: {count} | Previous: {prevCountRef.current}</p>
      <button onClick={startTimer}>Start</button>
      <button onClick={stopTimer}>Stop</button>
      <input ref={inputRef} placeholder="Focus me" />
      <button onClick={focusInput}>Focus Input</button>
    </div>
  );
}
```

#### useLayoutEffect

Identical to `useEffect`, but fires synchronously **after DOM mutations and before the browser paints**. Use it when you need to read layout from the DOM and synchronously re-render.

```jsx
function Tooltip({ targetRef, children }) {
  const tooltipRef = useRef(null);
  const [position, setPosition] = useState({ top: 0, left: 0 });

  // useLayoutEffect runs before paint -> no visual flicker
  useLayoutEffect(() => {
    if (!targetRef.current || !tooltipRef.current) return;

    const targetRect = targetRef.current.getBoundingClientRect();
    const tooltipRect = tooltipRef.current.getBoundingClientRect();

    setPosition({
      top: targetRect.top - tooltipRect.height - 8,
      left: targetRect.left + (targetRect.width - tooltipRect.width) / 2,
    });
  }, [targetRef]);

  return (
    <div
      ref={tooltipRef}
      style={{
        position: "fixed",
        top: position.top,
        left: position.left,
      }}
    >
      {children}
    </div>
  );
}
```

**Rule of thumb:** Use `useEffect` by default. Switch to `useLayoutEffect` only if you see a flicker because `useEffect` runs too late.

---

### 2.2 Custom Hooks with Practical Examples

#### useDebounce

```jsx
function useDebounce(value, delay = 500) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => clearTimeout(timer);
  }, [value, delay]);

  return debouncedValue;
}

// Usage
function SearchComponent() {
  const [query, setQuery] = useState("");
  const debouncedQuery = useDebounce(query, 300);

  useEffect(() => {
    if (debouncedQuery) {
      // API call only fires 300ms after user stops typing
      fetch(`/api/search?q=${debouncedQuery}`)
        .then((res) => res.json())
        .then(setResults);
    }
  }, [debouncedQuery]);

  return <input value={query} onChange={(e) => setQuery(e.target.value)} />;
}
```

#### useFetch

```jsx
function useFetch(url, options = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Serialize options to use in dependency array
  const optionsRef = useRef(options);
  optionsRef.current = options;

  useEffect(() => {
    if (!url) {
      setLoading(false);
      return;
    }

    const controller = new AbortController();
    let isMounted = true;

    async function fetchData() {
      setLoading(true);
      setError(null);

      try {
        const response = await fetch(url, {
          ...optionsRef.current,
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const json = await response.json();
        if (isMounted) setData(json);
      } catch (err) {
        if (isMounted && err.name !== "AbortError") {
          setError(err.message);
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    }

    fetchData();

    return () => {
      isMounted = false;
      controller.abort();
    };
  }, [url]);

  return { data, loading, error };
}

// Usage
function UserProfile({ userId }) {
  const { data: user, loading, error } = useFetch(`/api/users/${userId}`);

  if (loading) return <Spinner />;
  if (error) return <ErrorMessage message={error} />;
  return <div>{user.name}</div>;
}
```

#### useLocalStorage

```jsx
function useLocalStorage(key, initialValue) {
  // Lazy initialization: read from localStorage on first render
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      console.warn(`Error reading localStorage key "${key}":`, error);
      return initialValue;
    }
  });

  // Update localStorage whenever value changes
  const setValue = useCallback(
    (value) => {
      try {
        // Allow value to be a function (same API as useState)
        const valueToStore = value instanceof Function ? value(storedValue) : value;
        setStoredValue(valueToStore);
        window.localStorage.setItem(key, JSON.stringify(valueToStore));
      } catch (error) {
        console.warn(`Error setting localStorage key "${key}":`, error);
      }
    },
    [key, storedValue]
  );

  // Listen for changes from other tabs/windows
  useEffect(() => {
    const handleStorageChange = (e) => {
      if (e.key === key && e.newValue) {
        setStoredValue(JSON.parse(e.newValue));
      }
    };
    window.addEventListener("storage", handleStorageChange);
    return () => window.removeEventListener("storage", handleStorageChange);
  }, [key]);

  return [storedValue, setValue];
}

// Usage
function App() {
  const [theme, setTheme] = useLocalStorage("theme", "light");
  const [user, setUser] = useLocalStorage("user", null);

  return (
    <button onClick={() => setTheme((t) => (t === "light" ? "dark" : "light"))}>
      Current theme: {theme}
    </button>
  );
}
```

#### usePrevious

```jsx
function usePrevious(value) {
  const ref = useRef();

  useEffect(() => {
    ref.current = value;
  }, [value]);

  return ref.current; // returns the value from the previous render
}

// Usage
function Counter() {
  const [count, setCount] = useState(0);
  const prevCount = usePrevious(count);

  return (
    <p>
      Current: {count}, Previous: {prevCount}
      {count > prevCount ? " (increased)" : count < prevCount ? " (decreased)" : ""}
    </p>
  );
}
```

#### useOnClickOutside

```jsx
function useOnClickOutside(ref, handler) {
  useEffect(() => {
    const listener = (event) => {
      // Do nothing if clicking ref's element or its descendants
      if (!ref.current || ref.current.contains(event.target)) {
        return;
      }
      handler(event);
    };

    document.addEventListener("mousedown", listener);
    document.addEventListener("touchstart", listener);

    return () => {
      document.removeEventListener("mousedown", listener);
      document.removeEventListener("touchstart", listener);
    };
  }, [ref, handler]);
}

// Usage
function Dropdown() {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef(null);

  useOnClickOutside(dropdownRef, () => setIsOpen(false));

  return (
    <div ref={dropdownRef}>
      <button onClick={() => setIsOpen(!isOpen)}>Menu</button>
      {isOpen && (
        <ul className="dropdown-menu">
          <li>Option 1</li>
          <li>Option 2</li>
          <li>Option 3</li>
        </ul>
      )}
    </div>
  );
}
```

---

### 2.3 Rules of Hooks

1. **Only call hooks at the top level.** Never inside loops, conditions, or nested functions.
2. **Only call hooks from React functions.** Either functional components or custom hooks.

```jsx
// WRONG: Hook inside a condition
function MyComponent({ showExtra }) {
  const [name, setName] = useState(""); // Always runs - OK

  if (showExtra) {
    const [extra, setExtra] = useState(""); // BREAKS hook order
  }

  useEffect(() => { /* ... */ }, []); // This hook's index shifts -> chaos
}

// CORRECT: Move condition inside the hook
function MyComponent({ showExtra }) {
  const [name, setName] = useState("");
  const [extra, setExtra] = useState(""); // Always call it

  useEffect(() => {
    if (showExtra) {
      // conditional logic here
    }
  }, [showExtra]);
}
```

**Why?** React relies on the ORDER of hook calls to map state to hooks. On every render, hooks must be called in the exact same order.

---

### 2.4 Common Pitfalls

#### Stale Closures

```jsx
function StaleClosureExample() {
  const [count, setCount] = useState(0);

  useEffect(() => {
    // BUG: This closure captures count = 0 and never updates
    const interval = setInterval(() => {
      console.log("Count is:", count); // Always logs 0
      setCount(count + 1);            // Always sets to 1
    }, 1000);
    return () => clearInterval(interval);
  }, []); // Empty deps -> closure created once with count = 0

  // FIX 1: Add count to dependencies (creates new interval each time)
  useEffect(() => {
    const interval = setInterval(() => {
      setCount(count + 1);
    }, 1000);
    return () => clearInterval(interval);
  }, [count]);

  // FIX 2: Use functional update (preferred - keeps empty deps)
  useEffect(() => {
    const interval = setInterval(() => {
      setCount((prev) => prev + 1); // Always uses latest state
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  // FIX 3: Use a ref to access the latest value
  const countRef = useRef(count);
  countRef.current = count;

  useEffect(() => {
    const interval = setInterval(() => {
      console.log("Count is:", countRef.current); // Always the latest
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  return <p>{count}</p>;
}
```

#### Infinite Loops

```jsx
function InfiniteLoopExamples() {
  const [data, setData] = useState([]);

  // BUG 1: Missing dependency array -> runs after EVERY render
  useEffect(() => {
    setData([1, 2, 3]); // triggers re-render -> effect runs again -> infinite loop
  }); // FIX: add dependency array: }, []);

  // BUG 2: Object/array in dependency (new reference every render)
  const options = { page: 1, limit: 10 }; // new object every render
  useEffect(() => {
    fetchData(options);
  }, [options]); // Always different reference -> infinite loop!

  // FIX: useMemo the object or list primitive deps
  const stableOptions = useMemo(() => ({ page: 1, limit: 10 }), []);
  useEffect(() => {
    fetchData(stableOptions);
  }, [stableOptions]);

  // Or even better: list primitives
  const [page] = useState(1);
  const [limit] = useState(10);
  useEffect(() => {
    fetchData({ page, limit });
  }, [page, limit]); // Primitives are compared by value

  // BUG 3: Setting state that is also a dependency
  useEffect(() => {
    setData((prev) => [...prev, newItem]); // data changes -> effect runs -> data changes...
  }, [data]); // FIX: remove data from deps if not needed, or add a guard condition

  return null;
}
```

---

## 3. State Management

### 3.1 Context API with useReducer Pattern

This is the "Redux-lite" pattern -- often sufficient for small to medium apps.

```jsx
// authContext.js
import { createContext, useContext, useReducer, useMemo } from "react";

// Types
const AUTH_ACTIONS = {
  LOGIN_START: "LOGIN_START",
  LOGIN_SUCCESS: "LOGIN_SUCCESS",
  LOGIN_FAILURE: "LOGIN_FAILURE",
  LOGOUT: "LOGOUT",
  UPDATE_USER: "UPDATE_USER",
};

// Reducer
function authReducer(state, action) {
  switch (action.type) {
    case AUTH_ACTIONS.LOGIN_START:
      return { ...state, loading: true, error: null };
    case AUTH_ACTIONS.LOGIN_SUCCESS:
      return { ...state, loading: false, user: action.payload, isAuthenticated: true };
    case AUTH_ACTIONS.LOGIN_FAILURE:
      return { ...state, loading: false, error: action.payload, isAuthenticated: false };
    case AUTH_ACTIONS.LOGOUT:
      return { ...initialState };
    case AUTH_ACTIONS.UPDATE_USER:
      return { ...state, user: { ...state.user, ...action.payload } };
    default:
      throw new Error(`Unhandled action type: ${action.type}`);
  }
}

const initialState = {
  user: null,
  isAuthenticated: false,
  loading: false,
  error: null,
};

// Separate contexts for state and dispatch to prevent unnecessary re-renders
const AuthStateContext = createContext(undefined);
const AuthDispatchContext = createContext(undefined);

// Provider
export function AuthProvider({ children }) {
  const [state, dispatch] = useReducer(authReducer, initialState);

  // Memoize to prevent re-renders when parent re-renders
  const stateValue = useMemo(() => state, [state]);

  return (
    <AuthStateContext.Provider value={stateValue}>
      <AuthDispatchContext.Provider value={dispatch}>
        {children}
      </AuthDispatchContext.Provider>
    </AuthStateContext.Provider>
  );
}

// Custom hooks
export function useAuthState() {
  const context = useContext(AuthStateContext);
  if (context === undefined) {
    throw new Error("useAuthState must be used within an AuthProvider");
  }
  return context;
}

export function useAuthDispatch() {
  const context = useContext(AuthDispatchContext);
  if (context === undefined) {
    throw new Error("useAuthDispatch must be used within an AuthProvider");
  }
  return context;
}

// Action creators (for convenience)
export function useAuth() {
  const state = useAuthState();
  const dispatch = useAuthDispatch();

  const login = async (email, password) => {
    dispatch({ type: AUTH_ACTIONS.LOGIN_START });
    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      if (!res.ok) throw new Error("Invalid credentials");
      const user = await res.json();
      localStorage.setItem("token", user.token);
      dispatch({ type: AUTH_ACTIONS.LOGIN_SUCCESS, payload: user });
    } catch (error) {
      dispatch({ type: AUTH_ACTIONS.LOGIN_FAILURE, payload: error.message });
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    dispatch({ type: AUTH_ACTIONS.LOGOUT });
  };

  return { ...state, login, logout };
}
```

```jsx
// Usage in App.js
function App() {
  return (
    <AuthProvider>
      <Router>
        <Navigation />
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

// Usage in a component
function LoginPage() {
  const { login, loading, error } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    login(email, password);
  };

  return (
    <form onSubmit={handleSubmit}>
      {error && <div className="error">{error}</div>}
      <input value={email} onChange={(e) => setEmail(e.target.value)} />
      <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button disabled={loading}>{loading ? "Logging in..." : "Login"}</button>
    </form>
  );
}
```

---

### 3.2 Redux Toolkit (RTK)

#### Slices

```jsx
// features/todos/todosSlice.js
import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";

// Async thunk for API calls
export const fetchTodos = createAsyncThunk(
  "todos/fetchTodos",
  async (_, { rejectWithValue }) => {
    try {
      const response = await fetch("/api/todos");
      if (!response.ok) throw new Error("Failed to fetch");
      return await response.json();
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

export const addTodo = createAsyncThunk(
  "todos/addTodo",
  async (text, { rejectWithValue }) => {
    try {
      const response = await fetch("/api/todos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, completed: false }),
      });
      return await response.json();
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

const todosSlice = createSlice({
  name: "todos",
  initialState: {
    items: [],
    status: "idle", // "idle" | "loading" | "succeeded" | "failed"
    error: null,
    filter: "all",
  },
  reducers: {
    // Redux Toolkit uses Immer under the hood, so you CAN "mutate" state
    toggleTodo(state, action) {
      const todo = state.items.find((t) => t.id === action.payload);
      if (todo) todo.completed = !todo.completed; // this is fine with Immer
    },
    removeTodo(state, action) {
      state.items = state.items.filter((t) => t.id !== action.payload);
    },
    setFilter(state, action) {
      state.filter = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchTodos.pending, (state) => {
        state.status = "loading";
      })
      .addCase(fetchTodos.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.items = action.payload;
      })
      .addCase(fetchTodos.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.payload;
      })
      .addCase(addTodo.fulfilled, (state, action) => {
        state.items.push(action.payload); // Immer makes this safe
      });
  },
});

// Export actions and reducer
export const { toggleTodo, removeTodo, setFilter } = todosSlice.actions;
export default todosSlice.reducer;

// Selectors
export const selectAllTodos = (state) => state.todos.items;
export const selectTodosByFilter = (state) => {
  const { items, filter } = state.todos;
  if (filter === "completed") return items.filter((t) => t.completed);
  if (filter === "active") return items.filter((t) => !t.completed);
  return items;
};
```

#### Store Configuration

```jsx
// app/store.js
import { configureStore } from "@reduxjs/toolkit";
import todosReducer from "../features/todos/todosSlice";
import authReducer from "../features/auth/authSlice";

export const store = configureStore({
  reducer: {
    todos: todosReducer,
    auth: authReducer,
  },
  // middleware is automatically set up (includes thunk by default)
});

// app/hooks.js - typed hooks (useful even in JS for autocomplete)
import { useDispatch, useSelector } from "react-redux";

export const useAppDispatch = () => useDispatch();
export const useAppSelector = useSelector;
```

#### RTK Query

```jsx
// services/api.js
import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";

export const apiSlice = createApi({
  reducerPath: "api",
  baseQuery: fetchBaseQuery({
    baseUrl: "/api",
    prepareHeaders: (headers) => {
      const token = localStorage.getItem("token");
      if (token) headers.set("Authorization", `Bearer ${token}`);
      return headers;
    },
  }),
  tagTypes: ["Post", "User"],
  endpoints: (builder) => ({
    // GET /api/posts
    getPosts: builder.query({
      query: ({ page = 1, limit = 10 }) => `/posts?page=${page}&limit=${limit}`,
      providesTags: (result) =>
        result
          ? [
              ...result.posts.map(({ id }) => ({ type: "Post", id })),
              { type: "Post", id: "LIST" },
            ]
          : [{ type: "Post", id: "LIST" }],
    }),

    // GET /api/posts/:id
    getPost: builder.query({
      query: (id) => `/posts/${id}`,
      providesTags: (result, error, id) => [{ type: "Post", id }],
    }),

    // POST /api/posts
    createPost: builder.mutation({
      query: (newPost) => ({
        url: "/posts",
        method: "POST",
        body: newPost,
      }),
      invalidatesTags: [{ type: "Post", id: "LIST" }],
    }),

    // PUT /api/posts/:id
    updatePost: builder.mutation({
      query: ({ id, ...patch }) => ({
        url: `/posts/${id}`,
        method: "PUT",
        body: patch,
      }),
      invalidatesTags: (result, error, { id }) => [{ type: "Post", id }],
    }),

    // DELETE /api/posts/:id
    deletePost: builder.mutation({
      query: (id) => ({
        url: `/posts/${id}`,
        method: "DELETE",
      }),
      invalidatesTags: (result, error, id) => [
        { type: "Post", id },
        { type: "Post", id: "LIST" },
      ],
    }),
  }),
});

export const {
  useGetPostsQuery,
  useGetPostQuery,
  useCreatePostMutation,
  useUpdatePostMutation,
  useDeletePostMutation,
} = apiSlice;
```

```jsx
// Usage in components
function PostsList() {
  const { data, isLoading, isError, error } = useGetPostsQuery({ page: 1, limit: 10 });
  const [deletePost, { isLoading: isDeleting }] = useDeletePostMutation();

  if (isLoading) return <Spinner />;
  if (isError) return <p>Error: {error.message}</p>;

  return (
    <ul>
      {data.posts.map((post) => (
        <li key={post.id}>
          <h3>{post.title}</h3>
          <button onClick={() => deletePost(post.id)} disabled={isDeleting}>
            Delete
          </button>
        </li>
      ))}
    </ul>
  );
}
```

---

### 3.3 Zustand / Recoil Basics

#### Zustand

Zustand is a minimal state management library with no boilerplate.

```jsx
import { create } from "zustand";
import { devtools, persist } from "zustand/middleware";

const useStore = create(
  devtools(
    persist(
      (set, get) => ({
        // State
        bears: 0,
        fish: [],

        // Actions
        addBear: () => set((state) => ({ bears: state.bears + 1 })),
        removeBear: () =>
          set((state) => ({ bears: Math.max(0, state.bears - 1) })),

        addFish: (fish) => set((state) => ({ fish: [...state.fish, fish] })),
        removeAllFish: () => set({ fish: [] }),

        // Async action
        fetchFish: async () => {
          const response = await fetch("/api/fish");
          const fish = await response.json();
          set({ fish });
        },

        // Access current state with get()
        feedBears: () => {
          const { bears, fish } = get();
          if (fish.length >= bears) {
            set({ fish: fish.slice(bears) });
          }
        },
      }),
      { name: "bear-storage" } // localStorage key for persist middleware
    )
  )
);

// Usage - only subscribes to bears, won't re-render when fish changes
function BearCounter() {
  const bears = useStore((state) => state.bears);
  const addBear = useStore((state) => state.addBear);
  return <button onClick={addBear}>Bears: {bears}</button>;
}
```

#### Recoil (Basics)

```jsx
import { atom, selector, useRecoilState, useRecoilValue } from "recoil";

// Atoms: units of state
const todosAtom = atom({
  key: "todosState",
  default: [],
});

const filterAtom = atom({
  key: "todoFilterState",
  default: "all",
});

// Selector: derived state
const filteredTodosSelector = selector({
  key: "filteredTodosState",
  get: ({ get }) => {
    const todos = get(todosAtom);
    const filter = get(filterAtom);
    switch (filter) {
      case "completed": return todos.filter((t) => t.completed);
      case "active": return todos.filter((t) => !t.completed);
      default: return todos;
    }
  },
});

// Usage
function TodoList() {
  const [todos, setTodos] = useRecoilState(todosAtom);
  const filteredTodos = useRecoilValue(filteredTodosSelector);
  // ...
}
```

---

### 3.4 When to Use What

| Solution         | Best For                                         | Complexity |
| ---------------- | ------------------------------------------------ | ---------- |
| `useState`       | Local component state                            | Low        |
| `useReducer`     | Complex local state with multiple actions         | Low-Med    |
| Context + Reducer| Small-medium apps, auth, theme, locale           | Medium     |
| Zustand          | Medium apps needing simple global state          | Low        |
| Redux Toolkit    | Large apps, complex state, team consistency       | Medium     |
| RTK Query        | Server state (caching, sync, optimistic updates) | Medium     |
| React Query (TanStack Query) | Server state (alternative to RTK Query) | Medium |
| Recoil/Jotai     | Atomic state, fine-grained subscriptions         | Low-Med    |

**Key insight for interviews:** Distinguish between **client state** (UI state, form state) and **server state** (cached API data). Use React Query or RTK Query for server state, and simpler solutions for client state.

---

## 4. Performance Optimization

### 4.1 React.memo, useMemo, useCallback

```jsx
// React.memo: skip re-render if props haven't changed
const ExpensiveList = React.memo(function ExpensiveList({ items, onItemClick }) {
  console.log("ExpensiveList rendered");
  return (
    <ul>
      {items.map((item) => (
        <li key={item.id} onClick={() => onItemClick(item.id)}>
          {item.name}
        </li>
      ))}
    </ul>
  );
});

// Custom comparison function
const MemoizedComponent = React.memo(
  function MyComponent({ user, onClick }) {
    return <div onClick={onClick}>{user.name}</div>;
  },
  (prevProps, nextProps) => {
    // Return true if props are equal (skip re-render)
    // Return false if props differ (re-render)
    return (
      prevProps.user.id === nextProps.user.id &&
      prevProps.user.name === nextProps.user.name
    );
    // Note: we intentionally skip onClick comparison
  }
);

// Parent component using all three optimizations together
function ParentComponent() {
  const [count, setCount] = useState(0);
  const [items, setItems] = useState([
    { id: 1, name: "Item 1" },
    { id: 2, name: "Item 2" },
  ]);

  // useCallback: stable function reference
  const handleItemClick = useCallback((id) => {
    setItems((prev) =>
      prev.map((item) =>
        item.id === id ? { ...item, selected: !item.selected } : item
      )
    );
  }, []);

  // useMemo: expensive derived data
  const sortedItems = useMemo(() => {
    return [...items].sort((a, b) => a.name.localeCompare(b.name));
  }, [items]);

  return (
    <div>
      {/* Incrementing count does NOT re-render ExpensiveList
          because sortedItems and handleItemClick references are stable */}
      <button onClick={() => setCount((c) => c + 1)}>Count: {count}</button>
      <ExpensiveList items={sortedItems} onItemClick={handleItemClick} />
    </div>
  );
}
```

---

### 4.2 Code Splitting with React.lazy and Suspense

```jsx
import { lazy, Suspense } from "react";
import { Routes, Route } from "react-router-dom";

// Lazy load route components - each becomes a separate JS bundle
const Dashboard = lazy(() => import("./pages/Dashboard"));
const Profile = lazy(() => import("./pages/Profile"));
const Settings = lazy(() => import("./pages/Settings"));

// Named export lazy loading
const AdminPanel = lazy(() =>
  import("./pages/Admin").then((module) => ({
    default: module.AdminPanel,
  }))
);

// Prefetch on hover for better UX
const importProfile = () => import("./pages/Profile");

function Navigation() {
  return (
    <nav>
      <Link to="/dashboard">Dashboard</Link>
      <Link to="/profile" onMouseEnter={importProfile}>
        Profile {/* Start loading when user hovers */}
      </Link>
    </nav>
  );
}

function App() {
  return (
    <Suspense fallback={<FullPageSpinner />}>
      <Routes>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="/admin" element={<AdminPanel />} />
      </Routes>
    </Suspense>
  );
}

// Nested Suspense boundaries for granular loading states
function DashboardPage() {
  return (
    <div>
      <h1>Dashboard</h1>
      <Suspense fallback={<ChartSkeleton />}>
        <LazyChart />
      </Suspense>
      <Suspense fallback={<TableSkeleton />}>
        <LazyDataTable />
      </Suspense>
    </div>
  );
}
```

---

### 4.3 Virtualization (react-window)

Render only visible items in long lists instead of the entire list.

```jsx
import { FixedSizeList as List } from "react-window";
import AutoSizer from "react-virtualized-auto-sizer";

// 10,000 items but only ~20 are in the DOM at any time
function VirtualizedList({ items }) {
  const Row = ({ index, style }) => (
    <div style={style} className={index % 2 === 0 ? "even-row" : "odd-row"}>
      <span>{items[index].name}</span>
      <span>{items[index].email}</span>
    </div>
  );

  return (
    <AutoSizer>
      {({ height, width }) => (
        <List
          height={height}
          width={width}
          itemCount={items.length}
          itemSize={50} // Each row is 50px tall
          overscanCount={5} // Render 5 extra items above/below viewport
        >
          {Row}
        </List>
      )}
    </AutoSizer>
  );
}

// Variable size list for chat messages, etc.
import { VariableSizeList } from "react-window";

function ChatMessages({ messages }) {
  const listRef = useRef(null);

  const getItemSize = (index) => {
    // Estimate height based on message length
    const msg = messages[index];
    return Math.max(50, Math.ceil(msg.text.length / 50) * 20 + 40);
  };

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    listRef.current?.scrollToItem(messages.length - 1);
  }, [messages.length]);

  const Row = ({ index, style }) => (
    <div style={style} className={`message ${messages[index].isMine ? "mine" : "theirs"}`}>
      <p>{messages[index].text}</p>
      <span className="timestamp">{messages[index].time}</span>
    </div>
  );

  return (
    <VariableSizeList
      ref={listRef}
      height={600}
      width={400}
      itemCount={messages.length}
      itemSize={getItemSize}
    >
      {Row}
    </VariableSizeList>
  );
}
```

---

### 4.4 Avoiding Unnecessary Re-renders

```jsx
// Problem 1: Object/array literals in JSX create new references every render
// BAD
function Parent() {
  return (
    <Child style={{ color: "red" }} />    // New object every render
    <Child items={[1, 2, 3]} />            // New array every render
    <Child onClick={() => doSomething()} /> // New function every render
  );
}

// GOOD
const style = { color: "red" };
const items = [1, 2, 3];
function Parent() {
  const handleClick = useCallback(() => doSomething(), []);
  return (
    <Child style={style} />
    <Child items={items} />
    <Child onClick={handleClick} />
  );
}

// Problem 2: Context causes all consumers to re-render
// BAD: One giant context
const AppContext = createContext();
function AppProvider({ children }) {
  const [user, setUser] = useState(null);
  const [theme, setTheme] = useState("light");
  const [notifications, setNotifications] = useState([]);
  // When notifications update, components that only need theme also re-render
  return (
    <AppContext.Provider value={{ user, theme, notifications }}>
      {children}
    </AppContext.Provider>
  );
}

// GOOD: Split into separate contexts
const UserContext = createContext();
const ThemeContext = createContext();
const NotificationContext = createContext();

// Problem 3: Children re-render when parent re-renders
// GOOD: Use composition to avoid re-renders
function App() {
  return (
    <ScrollTracker>
      <ExpensiveTree />  {/* This is passed as children.
                             It does NOT re-render when ScrollTracker's state changes
                             because it was created in App's render scope */}
    </ScrollTracker>
  );
}

function ScrollTracker({ children }) {
  const [scrollY, setScrollY] = useState(0);
  useEffect(() => {
    const handler = () => setScrollY(window.scrollY);
    window.addEventListener("scroll", handler);
    return () => window.removeEventListener("scroll", handler);
  }, []);

  return (
    <div>
      <p>Scroll position: {scrollY}</p>
      {children} {/* children is a stable reference - no re-render */}
    </div>
  );
}
```

---

### 4.5 Profiling with React DevTools

**Steps to profile:**

1. Install React DevTools browser extension.
2. Open DevTools -> Profiler tab.
3. Click Record, interact with your app, click Stop.
4. Analyze the flame chart:
   - Gray bars = components that didn't re-render
   - Colored bars = components that did re-render (hotter colors = slower)

**Programmatic profiling:**

```jsx
import { Profiler } from "react";

function onRender(id, phase, actualDuration, baseDuration, startTime, commitTime) {
  // id: the Profiler tree's id
  // phase: "mount" | "update"
  // actualDuration: time spent rendering the committed update
  // baseDuration: estimated time to render entire subtree without memoization
  console.table({ id, phase, actualDuration, baseDuration });
}

function App() {
  return (
    <Profiler id="Dashboard" onRender={onRender}>
      <Dashboard />
    </Profiler>
  );
}
```

**Quick checklist for performance issues:**

1. Is a component re-rendering when it should not? -> `React.memo`
2. Is an expensive calculation running on every render? -> `useMemo`
3. Are new function references causing child re-renders? -> `useCallback`
4. Is the entire app re-rendering from context changes? -> Split context
5. Is the list too long? -> Virtualize with react-window
6. Is the bundle too large? -> Code split with `React.lazy`

---

## 5. Advanced Patterns

### 5.1 Higher Order Components (HOC)

A HOC is a function that takes a component and returns a new component with additional props or behavior.

```jsx
// withAuth HOC - adds authentication check
function withAuth(WrappedComponent) {
  return function AuthenticatedComponent(props) {
    const { isAuthenticated, loading } = useAuth();
    const navigate = useNavigate();

    useEffect(() => {
      if (!loading && !isAuthenticated) {
        navigate("/login");
      }
    }, [isAuthenticated, loading, navigate]);

    if (loading) return <Spinner />;
    if (!isAuthenticated) return null;

    return <WrappedComponent {...props} />;
  };
}

// withLogging HOC - logs renders and prop changes
function withLogging(WrappedComponent) {
  const componentName = WrappedComponent.displayName || WrappedComponent.name || "Component";

  function LoggedComponent(props) {
    const prevPropsRef = useRef(props);

    useEffect(() => {
      const changedProps = Object.entries(props).reduce((acc, [key, value]) => {
        if (prevPropsRef.current[key] !== value) {
          acc[key] = { from: prevPropsRef.current[key], to: value };
        }
        return acc;
      }, {});

      if (Object.keys(changedProps).length > 0) {
        console.log(`[${componentName}] Props changed:`, changedProps);
      }
      prevPropsRef.current = props;
    });

    return <WrappedComponent {...props} />;
  }

  LoggedComponent.displayName = `withLogging(${componentName})`;
  return LoggedComponent;
}

// Usage
const ProtectedDashboard = withAuth(Dashboard);
const LoggedUserList = withLogging(UserList);
```

**Note:** In modern React, custom hooks have largely replaced HOCs. Use HOCs when you need to wrap JSX or handle cross-cutting concerns that affect rendering.

---

### 5.2 Render Props

A pattern where a component accepts a function as a prop (or children) and calls it to determine what to render.

```jsx
// Mouse tracker using render prop
function MouseTracker({ children }) {
  const [position, setPosition] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const handleMouseMove = (e) => {
      setPosition({ x: e.clientX, y: e.clientY });
    };
    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, []);

  return children(position);
}

// Usage
function App() {
  return (
    <MouseTracker>
      {({ x, y }) => (
        <div>
          <p>Mouse position: ({x}, {y})</p>
          <div
            style={{
              position: "fixed",
              left: x - 10,
              top: y - 10,
              width: 20,
              height: 20,
              borderRadius: "50%",
              background: "red",
              pointerEvents: "none",
            }}
          />
        </div>
      )}
    </MouseTracker>
  );
}

// Toggle render prop component
function Toggle({ children }) {
  const [isOn, setIsOn] = useState(false);
  const toggle = useCallback(() => setIsOn((prev) => !prev), []);

  return children({ isOn, toggle });
}

// Usage
function App() {
  return (
    <Toggle>
      {({ isOn, toggle }) => (
        <div>
          <button onClick={toggle}>{isOn ? "ON" : "OFF"}</button>
          {isOn && <div className="content">Visible content</div>}
        </div>
      )}
    </Toggle>
  );
}
```

**Modern alternative:** Custom hooks accomplish the same thing more cleanly:

```jsx
function useMousePosition() {
  const [position, setPosition] = useState({ x: 0, y: 0 });
  useEffect(() => {
    const handler = (e) => setPosition({ x: e.clientX, y: e.clientY });
    window.addEventListener("mousemove", handler);
    return () => window.removeEventListener("mousemove", handler);
  }, []);
  return position;
}
```

---

### 5.3 Compound Components

Components that work together to form a complete UI pattern while sharing implicit state.

```jsx
import { createContext, useContext, useState, useCallback } from "react";

// Accordion using compound components pattern
const AccordionContext = createContext();

function Accordion({ children, allowMultiple = false }) {
  const [openItems, setOpenItems] = useState(new Set());

  const toggleItem = useCallback(
    (id) => {
      setOpenItems((prev) => {
        const next = new Set(prev);
        if (next.has(id)) {
          next.delete(id);
        } else {
          if (!allowMultiple) next.clear();
          next.add(id);
        }
        return next;
      });
    },
    [allowMultiple]
  );

  const isOpen = useCallback((id) => openItems.has(id), [openItems]);

  return (
    <AccordionContext.Provider value={{ toggleItem, isOpen }}>
      <div className="accordion">{children}</div>
    </AccordionContext.Provider>
  );
}

function AccordionItem({ children, id }) {
  const { isOpen } = useContext(AccordionContext);
  return (
    <div className={`accordion-item ${isOpen(id) ? "open" : ""}`} data-id={id}>
      {children}
    </div>
  );
}

function AccordionHeader({ children, id }) {
  const { toggleItem, isOpen } = useContext(AccordionContext);
  return (
    <button className="accordion-header" onClick={() => toggleItem(id)}>
      {children}
      <span>{isOpen(id) ? "▲" : "▼"}</span>
    </button>
  );
}

function AccordionPanel({ children, id }) {
  const { isOpen } = useContext(AccordionContext);
  if (!isOpen(id)) return null;
  return <div className="accordion-panel">{children}</div>;
}

// Attach sub-components
Accordion.Item = AccordionItem;
Accordion.Header = AccordionHeader;
Accordion.Panel = AccordionPanel;

// Usage - clean, declarative API
function FAQ() {
  return (
    <Accordion allowMultiple>
      <Accordion.Item id="q1">
        <Accordion.Header id="q1">What is React?</Accordion.Header>
        <Accordion.Panel id="q1">
          React is a JavaScript library for building user interfaces.
        </Accordion.Panel>
      </Accordion.Item>

      <Accordion.Item id="q2">
        <Accordion.Header id="q2">What are hooks?</Accordion.Header>
        <Accordion.Panel id="q2">
          Hooks let you use state and other React features in functional components.
        </Accordion.Panel>
      </Accordion.Item>
    </Accordion>
  );
}
```

---

### 5.4 Error Boundaries

Error boundaries catch JavaScript errors in their child component tree, log them, and display a fallback UI. They only work as class components (as of React 18).

```jsx
class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  // Update state so next render shows fallback UI
  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  // Log error information
  componentDidCatch(error, errorInfo) {
    console.error("Error caught by boundary:", error, errorInfo);
    // Send to error reporting service
    // logErrorToService(error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      // Custom fallback UI
      if (this.props.fallback) {
        return this.props.fallback(this.state.error, () =>
          this.setState({ hasError: false, error: null })
        );
      }
      return (
        <div className="error-boundary">
          <h2>Something went wrong.</h2>
          <button onClick={() => this.setState({ hasError: false })}>
            Try Again
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}

// Reusable wrapper with custom fallback
function AppErrorBoundary({ children }) {
  return (
    <ErrorBoundary
      fallback={(error, reset) => (
        <div className="error-page">
          <h1>Oops!</h1>
          <p>{error?.message || "An unexpected error occurred"}</p>
          <button onClick={reset}>Retry</button>
        </div>
      )}
    >
      {children}
    </ErrorBoundary>
  );
}

// Usage: wrap sections of your app
function App() {
  return (
    <AppErrorBoundary>
      <Header />
      <ErrorBoundary fallback={() => <p>Widget failed to load</p>}>
        <DashboardWidget />
      </ErrorBoundary>
      <ErrorBoundary fallback={() => <p>Chart failed to load</p>}>
        <Chart />
      </ErrorBoundary>
    </AppErrorBoundary>
  );
}
```

**Important:** Error boundaries do NOT catch errors in:
- Event handlers (use try/catch)
- Asynchronous code (setTimeout, promises)
- Server-side rendering
- Errors thrown in the error boundary itself

---

### 5.5 Portals

Portals render children into a DOM node outside the parent component's DOM hierarchy, while preserving React's event bubbling.

```jsx
import { createPortal } from "react-dom";

function Modal({ isOpen, onClose, children }) {
  if (!isOpen) return null;

  return createPortal(
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>
          &times;
        </button>
        {children}
      </div>
    </div>,
    document.getElementById("modal-root") // renders here in the DOM
  );
}

// Even though Modal renders in #modal-root,
// React events still bubble up through the React tree
function App() {
  const [showModal, setShowModal] = useState(false);

  return (
    <div onClick={() => console.log("App clicked")}>
      <button onClick={() => setShowModal(true)}>Open Modal</button>
      <Modal isOpen={showModal} onClose={() => setShowModal(false)}>
        {/* Clicking here still triggers "App clicked" in React's event system */}
        <h2>Modal Title</h2>
        <p>Modal content here</p>
      </Modal>
    </div>
  );
}

// Tooltip using portal (avoids overflow:hidden issues)
function Tooltip({ targetRef, children }) {
  const [coords, setCoords] = useState({ top: 0, left: 0 });

  useLayoutEffect(() => {
    if (!targetRef.current) return;
    const rect = targetRef.current.getBoundingClientRect();
    setCoords({
      top: rect.bottom + window.scrollY + 8,
      left: rect.left + window.scrollX + rect.width / 2,
    });
  }, [targetRef]);

  return createPortal(
    <div className="tooltip" style={{ position: "absolute", ...coords }}>
      {children}
    </div>,
    document.body
  );
}
```

---

### 5.6 Suspense and Concurrent Features

#### Suspense for Data Fetching (React 18+)

```jsx
import { Suspense, use } from "react";

// React 19: use() hook for promises
function UserProfile({ userPromise }) {
  const user = use(userPromise); // Suspends until promise resolves
  return <div>{user.name}</div>;
}

// React 18: Suspense with lazy loading and data libraries
// Works with frameworks like Next.js, Relay, or libraries that support Suspense
function App() {
  return (
    <Suspense fallback={<SkeletonUI />}>
      <UserProfile userId={1} />
    </Suspense>
  );
}
```

#### useTransition

```jsx
function TabContainer() {
  const [tab, setTab] = useState("home");
  const [isPending, startTransition] = useTransition();

  function selectTab(nextTab) {
    startTransition(() => {
      // This update is marked as non-urgent
      // React can interrupt it if more urgent updates come in
      setTab(nextTab);
    });
  }

  return (
    <div>
      <nav>
        {["home", "posts", "settings"].map((t) => (
          <button
            key={t}
            onClick={() => selectTab(t)}
            className={tab === t ? "active" : ""}
          >
            {t}
          </button>
        ))}
      </nav>
      <div style={{ opacity: isPending ? 0.6 : 1 }}>
        {tab === "home" && <Home />}
        {tab === "posts" && <Posts />}       {/* expensive component */}
        {tab === "settings" && <Settings />}
      </div>
    </div>
  );
}
```

#### useDeferredValue

```jsx
function SearchResults({ query }) {
  // Defers the value update - shows stale content while computing new content
  const deferredQuery = useDeferredValue(query);
  const isStale = query !== deferredQuery;

  const results = useMemo(
    () => heavyFilterOperation(allItems, deferredQuery),
    [deferredQuery]
  );

  return (
    <div style={{ opacity: isStale ? 0.7 : 1 }}>
      {results.map((item) => (
        <ResultItem key={item.id} item={item} />
      ))}
    </div>
  );
}
```

---

### 5.7 Server Components Basics

React Server Components (RSC) run on the server and send rendered output to the client. They never ship JavaScript to the browser.

**Key concepts:**

- **Server Components** (default in Next.js App Router): Run on the server, can access databases/filesystem directly, zero client JS bundle cost.
- **Client Components** (`"use client"` directive): Run on the client, can use hooks, event handlers, browser APIs.

```jsx
// app/page.js (Server Component by default in Next.js)
// This component NEVER ships JS to the client
import { db } from "@/lib/database";
import ClientSearch from "./ClientSearch";

async function PostsPage() {
  // Direct database access - no API needed
  const posts = await db.posts.findMany({
    orderBy: { createdAt: "desc" },
    take: 20,
  });

  return (
    <div>
      <h1>Blog Posts</h1>
      {/* Client component for interactive search */}
      <ClientSearch />
      {/* Server-rendered list */}
      <ul>
        {posts.map((post) => (
          <li key={post.id}>
            <h2>{post.title}</h2>
            <p>{post.excerpt}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default PostsPage;
```

```jsx
// app/ClientSearch.js (Client Component)
"use client"; // This directive marks it as a client component

import { useState } from "react";

export default function ClientSearch() {
  const [query, setQuery] = useState("");

  return (
    <input
      value={query}
      onChange={(e) => setQuery(e.target.value)}
      placeholder="Search posts..."
    />
  );
}
```

**Server Component rules:**
- Cannot use `useState`, `useEffect`, or any hooks
- Cannot use event handlers (`onClick`, etc.)
- Cannot use browser-only APIs (`window`, `localStorage`)
- CAN import and render Client Components
- CAN use `async/await` directly in the component
- CAN access backend resources (DB, file system, secrets)

---

## 6. React Router

### 6.1 React Router v6 Features

```jsx
import {
  BrowserRouter,
  Routes,
  Route,
  Link,
  NavLink,
  Navigate,
  Outlet,
  useNavigate,
  useParams,
  useSearchParams,
  useLocation,
} from "react-router-dom";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Basic routes */}
        <Route path="/" element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="about" element={<About />} />

          {/* Nested routes */}
          <Route path="dashboard" element={<ProtectedRoute><DashboardLayout /></ProtectedRoute>}>
            <Route index element={<DashboardHome />} />
            <Route path="analytics" element={<Analytics />} />
            <Route path="settings" element={<Settings />} />
          </Route>

          {/* Dynamic params */}
          <Route path="users/:userId" element={<UserProfile />} />
          <Route path="posts/:postId/comments/:commentId" element={<Comment />} />

          {/* Lazy loaded route */}
          <Route
            path="admin"
            element={
              <Suspense fallback={<Spinner />}>
                <LazyAdmin />
              </Suspense>
            }
          />

          {/* Catch-all 404 */}
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

// Layout with navigation and outlet for nested routes
function Layout() {
  return (
    <div>
      <nav>
        <NavLink to="/" className={({ isActive }) => (isActive ? "active" : "")}>
          Home
        </NavLink>
        <NavLink to="/dashboard">Dashboard</NavLink>
        <NavLink to="/about">About</NavLink>
      </nav>
      <main>
        <Outlet /> {/* Child routes render here */}
      </main>
      <footer>Footer</footer>
    </div>
  );
}

function DashboardLayout() {
  return (
    <div className="dashboard">
      <aside>
        <NavLink to="/dashboard">Overview</NavLink>
        <NavLink to="/dashboard/analytics">Analytics</NavLink>
        <NavLink to="/dashboard/settings">Settings</NavLink>
      </aside>
      <section>
        <Outlet /> {/* Nested dashboard routes render here */}
      </section>
    </div>
  );
}
```

#### Protected Routes

```jsx
function ProtectedRoute({ children, requiredRole }) {
  const { user, isAuthenticated, loading } = useAuth();
  const location = useLocation();

  if (loading) return <Spinner />;

  if (!isAuthenticated) {
    // Redirect to login, saving the attempted URL
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (requiredRole && user.role !== requiredRole) {
    return <Navigate to="/unauthorized" replace />;
  }

  return children;
}

// Login page that redirects back
function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  const from = location.state?.from?.pathname || "/dashboard";

  const handleLogin = async (credentials) => {
    await login(credentials);
    navigate(from, { replace: true }); // Go back to where they came from
  };

  return <LoginForm onSubmit={handleLogin} />;
}
```

#### Hooks

```jsx
function UserProfile() {
  const { userId } = useParams(); // Read URL params
  const navigate = useNavigate(); // Programmatic navigation
  const location = useLocation(); // Current location object
  const [searchParams, setSearchParams] = useSearchParams(); // Query string

  const tab = searchParams.get("tab") || "posts";

  return (
    <div>
      <h1>User {userId}</h1>
      <p>Current path: {location.pathname}</p>

      {/* Update query params without navigation */}
      <button onClick={() => setSearchParams({ tab: "posts" })}>Posts</button>
      <button onClick={() => setSearchParams({ tab: "followers" })}>Followers</button>

      {/* Programmatic navigation */}
      <button onClick={() => navigate(-1)}>Go Back</button>
      <button onClick={() => navigate("/dashboard")}>Dashboard</button>
      <button onClick={() => navigate(`/users/${userId}/edit`)}>Edit</button>
    </div>
  );
}
```

#### Lazy Loading Routes

```jsx
import { lazy, Suspense } from "react";

const Dashboard = lazy(() => import("./pages/Dashboard"));
const Profile = lazy(() => import("./pages/Profile"));
const Admin = lazy(() => import("./pages/Admin"));

function AppRoutes() {
  return (
    <Suspense fallback={<FullPageLoader />}>
      <Routes>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/admin" element={<Admin />} />
      </Routes>
    </Suspense>
  );
}
```

---

## 7. Testing

### 7.1 React Testing Library Basics

React Testing Library encourages testing from the user's perspective -- what they see and interact with, not implementation details.

```jsx
// Counter.jsx
function Counter({ initialCount = 0 }) {
  const [count, setCount] = useState(initialCount);
  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => setCount((c) => c + 1)}>Increment</button>
      <button onClick={() => setCount((c) => c - 1)}>Decrement</button>
      <button onClick={() => setCount(0)}>Reset</button>
    </div>
  );
}

// Counter.test.jsx
import { render, screen, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Counter from "./Counter";

describe("Counter", () => {
  test("renders with initial count", () => {
    render(<Counter initialCount={5} />);
    expect(screen.getByText("Count: 5")).toBeInTheDocument();
  });

  test("increments count when button is clicked", async () => {
    const user = userEvent.setup();
    render(<Counter />);

    await user.click(screen.getByRole("button", { name: /increment/i }));
    expect(screen.getByText("Count: 1")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /increment/i }));
    expect(screen.getByText("Count: 2")).toBeInTheDocument();
  });

  test("decrements count", async () => {
    const user = userEvent.setup();
    render(<Counter initialCount={3} />);

    await user.click(screen.getByRole("button", { name: /decrement/i }));
    expect(screen.getByText("Count: 2")).toBeInTheDocument();
  });

  test("resets count to zero", async () => {
    const user = userEvent.setup();
    render(<Counter initialCount={10} />);

    await user.click(screen.getByRole("button", { name: /reset/i }));
    expect(screen.getByText("Count: 0")).toBeInTheDocument();
  });
});
```

**Query priority (most accessible first):**

1. `getByRole` -- buttons, headings, links, etc.
2. `getByLabelText` -- form inputs
3. `getByPlaceholderText` -- input placeholders
4. `getByText` -- visible text
5. `getByDisplayValue` -- current input value
6. `getByAltText` -- images
7. `getByTestId` -- last resort

**Testing a form:**

```jsx
// LoginForm.test.jsx
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginForm from "./LoginForm";

describe("LoginForm", () => {
  test("submits form with email and password", async () => {
    const handleSubmit = jest.fn();
    const user = userEvent.setup();

    render(<LoginForm onSubmit={handleSubmit} />);

    await user.type(screen.getByLabelText(/email/i), "test@example.com");
    await user.type(screen.getByLabelText(/password/i), "password123");
    await user.click(screen.getByRole("button", { name: /log in/i }));

    expect(handleSubmit).toHaveBeenCalledWith({
      email: "test@example.com",
      password: "password123",
    });
  });

  test("shows validation error for empty email", async () => {
    const user = userEvent.setup();
    render(<LoginForm onSubmit={jest.fn()} />);

    await user.click(screen.getByRole("button", { name: /log in/i }));

    expect(screen.getByText(/email is required/i)).toBeInTheDocument();
  });

  test("disables submit button while loading", () => {
    render(<LoginForm onSubmit={jest.fn()} loading={true} />);
    expect(screen.getByRole("button", { name: /logging in/i })).toBeDisabled();
  });
});
```

---

### 7.2 Testing Hooks

```jsx
// useCounter.js
function useCounter(initialValue = 0) {
  const [count, setCount] = useState(initialValue);
  const increment = useCallback(() => setCount((c) => c + 1), []);
  const decrement = useCallback(() => setCount((c) => c - 1), []);
  const reset = useCallback(() => setCount(initialValue), [initialValue]);
  return { count, increment, decrement, reset };
}

// useCounter.test.js
import { renderHook, act } from "@testing-library/react";
import useCounter from "./useCounter";

describe("useCounter", () => {
  test("initializes with default value", () => {
    const { result } = renderHook(() => useCounter());
    expect(result.current.count).toBe(0);
  });

  test("initializes with custom value", () => {
    const { result } = renderHook(() => useCounter(10));
    expect(result.current.count).toBe(10);
  });

  test("increments the counter", () => {
    const { result } = renderHook(() => useCounter());
    act(() => {
      result.current.increment();
    });
    expect(result.current.count).toBe(1);
  });

  test("resets to initial value", () => {
    const { result } = renderHook(() => useCounter(5));
    act(() => {
      result.current.increment();
      result.current.increment();
    });
    expect(result.current.count).toBe(7);

    act(() => {
      result.current.reset();
    });
    expect(result.current.count).toBe(5);
  });
});
```

### Testing Async Components

```jsx
// UserList.jsx
function UserList() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("/api/users")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch");
        return res.json();
      })
      .then(setUsers)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Loading users...</p>;
  if (error) return <p role="alert">Error: {error}</p>;
  return (
    <ul>
      {users.map((user) => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
}

// UserList.test.jsx
import { render, screen, waitFor } from "@testing-library/react";
import UserList from "./UserList";

// Mock the global fetch
beforeEach(() => {
  global.fetch = jest.fn();
});

afterEach(() => {
  jest.restoreAllMocks();
});

test("displays loading state initially", () => {
  fetch.mockImplementation(() => new Promise(() => {})); // never resolves
  render(<UserList />);
  expect(screen.getByText(/loading users/i)).toBeInTheDocument();
});

test("displays users after successful fetch", async () => {
  fetch.mockResolvedValueOnce({
    ok: true,
    json: async () => [
      { id: 1, name: "Alice" },
      { id: 2, name: "Bob" },
    ],
  });

  render(<UserList />);

  // Wait for loading to disappear and users to appear
  expect(await screen.findByText("Alice")).toBeInTheDocument();
  expect(screen.getByText("Bob")).toBeInTheDocument();
  expect(screen.queryByText(/loading/i)).not.toBeInTheDocument();
});

test("displays error message on fetch failure", async () => {
  fetch.mockResolvedValueOnce({ ok: false, status: 500 });

  render(<UserList />);

  const alert = await screen.findByRole("alert");
  expect(alert).toHaveTextContent(/failed to fetch/i);
});
```

**Testing with context providers:**

```jsx
// Helper function for tests that need providers
function renderWithProviders(ui, { initialState, ...options } = {}) {
  function AllProviders({ children }) {
    return (
      <BrowserRouter>
        <AuthProvider>
          <ThemeProvider>{children}</ThemeProvider>
        </AuthProvider>
      </BrowserRouter>
    );
  }

  return render(ui, { wrapper: AllProviders, ...options });
}

// Usage
test("shows dashboard for authenticated user", () => {
  renderWithProviders(<Dashboard />);
  expect(screen.getByText(/welcome/i)).toBeInTheDocument();
});
```

---

## 8. Common Interview Questions (30+)

### Fundamentals

**Q1: What is the difference between Real DOM and Virtual DOM?**

The Real DOM is the actual browser document structure. Manipulating it directly is slow because every change can trigger layout recalculation, style computation, and repaint. The Virtual DOM is a lightweight JavaScript object representation of the Real DOM. React uses it to batch changes and minimize actual DOM operations. When state changes, React creates a new Virtual DOM tree, diffs it against the previous one (reconciliation), and applies only the minimal set of changes to the Real DOM.

**Q2: What is JSX? Is it mandatory?**

JSX is a syntax extension for JavaScript that looks like HTML. It is NOT mandatory -- you can use `React.createElement()` directly. JSX is compiled to `React.createElement()` calls by Babel. Since React 17, the new JSX transform compiles to `jsx()` from `react/jsx-runtime`, which means you no longer need to import React in every file just for JSX.

**Q3: What are Pure Components?**

A pure component (class: `React.PureComponent`, functional: `React.memo()`) only re-renders when its props or state change. `PureComponent` implements `shouldComponentUpdate` with a shallow comparison. `React.memo` wraps a functional component and performs a shallow comparison of props. "Pure" in this context means: same input always produces the same output.

**Q4: What is the difference between `state` and `props`?**

Props are read-only data passed from parent to child. State is mutable data owned by the component itself. Props flow down; state is local. When props change (because parent re-renders with different values), the child re-renders. When state changes (via `setState` or state setter), the component re-renders. The fundamental React pattern is lifting state up and passing it down as props.

**Q5: Why should you not update state directly?**

```jsx
// WRONG: Direct mutation - React doesn't know the state changed
this.state.name = "John"; // Class component
user.name = "John";        // Mutating state object in functional component

// CORRECT: Use the setter, which triggers a re-render
this.setState({ name: "John" });
setUser((prev) => ({ ...prev, name: "John" }));
```

Directly mutating state bypasses React's change detection. The component will not re-render, leading to the UI being out of sync with the data.

**Q6: What is the purpose of the `key` prop?**

Keys help React identify which items in a list have changed, been added, or removed. They must be stable, unique among siblings, and should not be array indices (unless the list is static and never reordered). Keys optimize reconciliation by allowing React to match elements between the old and new tree without re-mounting.

**Q7: What are synthetic events in React?**

React wraps native browser events in `SyntheticEvent` objects for cross-browser compatibility. They have the same interface as native events (`stopPropagation`, `preventDefault`) but work identically across browsers. Since React 17, events are delegated to the root container instead of `document`, which improved interoperability with non-React code.

---

### Hooks

**Q8: What are the rules of hooks?**

1. Only call hooks at the top level (not inside loops, conditions, or nested functions).
2. Only call hooks from React function components or custom hooks.

These rules exist because React relies on the call order to track which state belongs to which hook. The ESLint plugin `eslint-plugin-react-hooks` enforces these rules.

**Q9: What is the difference between `useEffect` and `useLayoutEffect`?**

`useEffect` runs asynchronously after the browser has painted the screen. `useLayoutEffect` runs synchronously after DOM mutations but before the browser paints. Use `useLayoutEffect` when you need to read DOM layout and make synchronous re-renders (e.g., measuring elements, adjusting positions) to avoid visual flicker.

**Q10: How do you handle stale closures in hooks?**

Stale closures occur when a callback captures an old value of state or props. Solutions:
1. **Functional updates:** `setCount(prev => prev + 1)` always uses the latest state.
2. **Add dependencies:** Include the variable in the useEffect dependency array.
3. **Use refs:** `useRef` always holds the latest value without causing re-renders.

**Q11: What is the difference between `useMemo` and `useCallback`?**

`useMemo` memoizes a computed **value**: `useMemo(() => expensiveCalc(a, b), [a, b])` returns the result.
`useCallback` memoizes a **function**: `useCallback((x) => doSomething(x, a), [a])` returns the function itself.
`useCallback(fn, deps)` is equivalent to `useMemo(() => fn, deps)`.

**Q12: When should you NOT use useMemo/useCallback?**

- When the computation is trivial (the memoization overhead exceeds the savings)
- When the component re-renders infrequently
- When the memoized value/function is not passed to child components or used in dependency arrays
- Premature optimization adds complexity without measurable benefit

**Q13: How does `useReducer` differ from `useState`?**

`useReducer` is preferable when:
- State logic is complex (multiple sub-values)
- Next state depends on the previous state
- Multiple state updates happen together
- You want to decouple state transition logic from the component

`useState` is sufficient for simple, independent state values.

---

### State Management

**Q14: Context API vs Redux -- when to use which?**

**Context API** is best for: low-frequency updates (theme, locale, auth), simple state, small-medium apps. It re-renders ALL consumers when the context value changes.

**Redux** (or RTK) is best for: frequent updates, complex state logic, large teams needing structure, middleware (logging, persistence), DevTools time-travel debugging. It allows precise subscriptions -- only components reading changed data re-render.

**Q15: What is prop drilling and how do you avoid it?**

Prop drilling is passing data through many intermediate components that do not use it, just to reach a deeply nested component. Solutions:
1. **Context API** -- provide data at a high level, consume anywhere below
2. **State management libraries** (Redux, Zustand) -- global store
3. **Component composition** -- restructure to pass components instead of data
4. **Render props / children as function**

**Q16: How does RTK Query handle caching?**

RTK Query uses a tag-based system. Queries "provide" tags, mutations "invalidate" tags. When a mutation invalidates a tag, all queries providing that tag automatically refetch. It also supports:
- Automatic cache lifetimes (keepUnusedDataFor)
- Polling (pollingInterval)
- Optimistic updates
- Cache entry lifecycle hooks

---

### Performance

**Q17: What causes unnecessary re-renders and how do you fix them?**

Common causes:
1. **Parent re-render** -> All children re-render. Fix: `React.memo`.
2. **New object/array/function references in props** -> Memoized children re-render. Fix: `useMemo` / `useCallback`.
3. **Context value changes** -> All consumers re-render. Fix: Split contexts, memoize context value.
4. **State update in parent** that does not affect children. Fix: Move state closer to where it's used.
5. **Inline object/array literals** as props. Fix: Extract to constants or memoize.

**Q18: Explain React.lazy and Suspense for code splitting.**

`React.lazy()` lets you render a dynamically imported component as a regular component. It must be used with `Suspense`, which shows a fallback while the lazy component loads.

```jsx
const OtherComponent = lazy(() => import('./OtherComponent'));

function MyComponent() {
  return (
    <Suspense fallback={<Loading />}>
      <OtherComponent />
    </Suspense>
  );
}
```

This splits `OtherComponent` into a separate bundle chunk, reducing the initial load time.

**Q19: What is React.memo and when does it fail to prevent re-renders?**

`React.memo` is a higher-order component that skips re-rendering if props have not changed (shallow comparison). It fails when:
- Props include new object/array/function references each render
- The component uses context that changed
- Internal state changes (it only prevents re-renders from parent, not self)

---

### Advanced

**Q20: What are Error Boundaries? Can you use them with hooks?**

Error Boundaries are React components that catch JavaScript errors in their child component tree. They must be class components (no hook equivalent yet). They catch errors during rendering, lifecycle methods, and constructors. They do NOT catch errors in event handlers, async code, SSR, or the boundary itself.

**Q21: What is the React Fiber architecture?**

Fiber is React's reconciliation engine (since React 16). Each React element has a corresponding Fiber node. Key features:
- Incremental rendering (split work across frames)
- Priority-based scheduling (urgent updates before less important ones)
- Ability to pause, abort, and reuse work
- Two-phase rendering: interruptible render phase + synchronous commit phase

**Q22: Explain the Compound Components pattern.**

Compound components share implicit state through Context, providing a flexible and expressive API. Think of `<select>` and `<option>` -- they work together implicitly. You create a parent component that manages state and child components that consume it via context, allowing users to compose UI declaratively.

**Q23: What are React Portals and when would you use them?**

Portals render children into a DOM node outside the parent's hierarchy. Use cases:
- Modals and dialogs (avoid z-index and overflow issues)
- Tooltips and popovers
- Notifications / toasts
React event bubbling still works through the React tree, not the DOM tree.

**Q24: What is the difference between Server Components and Client Components?**

Server Components run on the server, have zero client JS cost, can access backend resources directly, but cannot use hooks or event handlers. Client Components run in the browser, can use all React features (hooks, state, effects), but add to the JS bundle. Use Server Components for data fetching and static content; Client Components for interactivity.

---

### React Router

**Q25: What changed from React Router v5 to v6?**

Major changes:
- `<Switch>` replaced by `<Routes>`
- `<Route>` uses `element` prop instead of `component` or `render`
- Relative paths and links by default
- `useNavigate` replaces `useHistory`
- Nested routes with `<Outlet>`
- Built-in route ranking (no more exact prop needed)

**Q26: How do you implement protected routes in React Router v6?**

Create a wrapper component that checks authentication and either renders children or redirects to login. Use the `<Navigate>` component for redirection and `useLocation` to preserve the attempted URL for post-login redirect.

---

### Testing

**Q27: What is the testing philosophy of React Testing Library?**

"The more your tests resemble the way your software is used, the more confidence they can give you." Test from the user's perspective: query by role, label, and text (not by class name, ID, or component internals). Focus on behavior, not implementation.

**Q28: How do you test async operations with React Testing Library?**

Use `findBy*` queries (which are `waitFor` + `getBy*`), `waitFor` for assertions, and mock `fetch` or use MSW (Mock Service Worker) for API mocking. Always `await` async operations.

---

### Miscellaneous

**Q29: What is the difference between controlled and uncontrolled components?**

Controlled: React state drives the input value. Every change goes through `onChange -> setState -> re-render`. Uncontrolled: The DOM manages the input value. You read it via ref when needed. Controlled gives you full control (validation, formatting, conditional logic). Uncontrolled is simpler for basic forms.

**Q30: How does React handle events differently from vanilla JavaScript?**

React uses SyntheticEvents (cross-browser wrapper), delegates events to the root container (not individual elements), and automatically cleans up event listeners. In React 17+, events attach to the root DOM container, not `document`.

**Q31: What is reconciliation? How does React decide what to re-render?**

Reconciliation is the diffing algorithm. React compares the new element tree with the previous one:
1. Different types -> tear down old tree, build new
2. Same DOM type -> update changed attributes
3. Same component type -> update props, let component decide
4. Lists -> use keys to match elements efficiently

**Q32: What is the difference between `createElement` and `cloneElement`?**

`createElement` creates a new React element: `createElement('div', { className: 'box' }, 'Hello')`.
`cloneElement` clones an existing element and merges in new props: `cloneElement(element, { className: 'new-class' })`. `cloneElement` is used in HOCs and compound components to inject props into children.

**Q33: What are fragments and why use them?**

Fragments (`<Fragment>` or `<>...</>`) let you group multiple elements without adding an extra DOM node. This avoids breaking CSS layouts (flexbox, grid) and keeps the DOM clean.

**Q34: What is `forwardRef` and when do you need it?**

`forwardRef` lets a component pass a ref through to a child DOM element or component. It is necessary when:
- You want a parent to focus an input inside a child component
- You are building reusable component libraries
- You need to expose a DOM node for measurements

```jsx
const FancyInput = forwardRef(function FancyInput(props, ref) {
  return <input ref={ref} className="fancy" {...props} />;
});

// Parent can now do:
const inputRef = useRef(null);
<FancyInput ref={inputRef} />
// inputRef.current.focus() works
```

**Q35: What is `useImperativeHandle`?**

It customizes the ref value exposed to parent components when using `forwardRef`:

```jsx
const FancyInput = forwardRef(function FancyInput(props, ref) {
  const inputRef = useRef();

  useImperativeHandle(ref, () => ({
    focus: () => inputRef.current.focus(),
    clear: () => { inputRef.current.value = ""; },
    // Only expose these methods, not the full DOM node
  }));

  return <input ref={inputRef} {...props} />;
});
```

---

## 9. Coding Challenges

### Challenge 1: Build a Todo App with Hooks

```jsx
import { useState, useCallback, useMemo } from "react";

function generateId() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2);
}

function TodoApp() {
  const [todos, setTodos] = useState([]);
  const [input, setInput] = useState("");
  const [filter, setFilter] = useState("all"); // "all" | "active" | "completed"
  const [editingId, setEditingId] = useState(null);
  const [editText, setEditText] = useState("");

  const addTodo = useCallback(
    (e) => {
      e.preventDefault();
      const text = input.trim();
      if (!text) return;

      setTodos((prev) => [
        ...prev,
        { id: generateId(), text, completed: false, createdAt: new Date() },
      ]);
      setInput("");
    },
    [input]
  );

  const toggleTodo = useCallback((id) => {
    setTodos((prev) =>
      prev.map((todo) =>
        todo.id === id ? { ...todo, completed: !todo.completed } : todo
      )
    );
  }, []);

  const deleteTodo = useCallback((id) => {
    setTodos((prev) => prev.filter((todo) => todo.id !== id));
  }, []);

  const startEditing = useCallback((id, text) => {
    setEditingId(id);
    setEditText(text);
  }, []);

  const saveEdit = useCallback(
    (id) => {
      const text = editText.trim();
      if (!text) {
        deleteTodo(id);
      } else {
        setTodos((prev) =>
          prev.map((todo) => (todo.id === id ? { ...todo, text } : todo))
        );
      }
      setEditingId(null);
      setEditText("");
    },
    [editText, deleteTodo]
  );

  const clearCompleted = useCallback(() => {
    setTodos((prev) => prev.filter((todo) => !todo.completed));
  }, []);

  const filteredTodos = useMemo(() => {
    switch (filter) {
      case "active":
        return todos.filter((t) => !t.completed);
      case "completed":
        return todos.filter((t) => t.completed);
      default:
        return todos;
    }
  }, [todos, filter]);

  const remainingCount = useMemo(
    () => todos.filter((t) => !t.completed).length,
    [todos]
  );

  return (
    <div className="todo-app">
      <h1>Todo App</h1>

      <form onSubmit={addTodo}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="What needs to be done?"
          autoFocus
        />
        <button type="submit">Add</button>
      </form>

      <div className="filters">
        {["all", "active", "completed"].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={filter === f ? "active" : ""}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      <ul className="todo-list">
        {filteredTodos.map((todo) => (
          <li key={todo.id} className={todo.completed ? "completed" : ""}>
            <input
              type="checkbox"
              checked={todo.completed}
              onChange={() => toggleTodo(todo.id)}
            />

            {editingId === todo.id ? (
              <input
                value={editText}
                onChange={(e) => setEditText(e.target.value)}
                onBlur={() => saveEdit(todo.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") saveEdit(todo.id);
                  if (e.key === "Escape") setEditingId(null);
                }}
                autoFocus
              />
            ) : (
              <span onDoubleClick={() => startEditing(todo.id, todo.text)}>
                {todo.text}
              </span>
            )}

            <button onClick={() => deleteTodo(todo.id)} className="delete">
              &times;
            </button>
          </li>
        ))}
      </ul>

      <footer className="todo-footer">
        <span>{remainingCount} item{remainingCount !== 1 ? "s" : ""} left</span>
        {todos.some((t) => t.completed) && (
          <button onClick={clearCompleted}>Clear Completed</button>
        )}
      </footer>
    </div>
  );
}

export default TodoApp;
```

---

### Challenge 2: Implement Infinite Scroll

```jsx
import { useState, useEffect, useRef, useCallback } from "react";

function useInfiniteScroll(fetchFn) {
  const [items, setItems] = useState([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [error, setError] = useState(null);

  const loadMore = useCallback(async () => {
    if (loading || !hasMore) return;

    setLoading(true);
    setError(null);

    try {
      const newItems = await fetchFn(page);
      if (newItems.length === 0) {
        setHasMore(false);
      } else {
        setItems((prev) => [...prev, ...newItems]);
        setPage((prev) => prev + 1);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [page, loading, hasMore, fetchFn]);

  return { items, loading, hasMore, error, loadMore };
}

// Intersection Observer approach (preferred over scroll event)
function InfiniteScrollList() {
  const fetchPosts = useCallback(async (page) => {
    const res = await fetch(`/api/posts?page=${page}&limit=20`);
    if (!res.ok) throw new Error("Failed to fetch");
    const data = await res.json();
    return data.posts;
  }, []);

  const { items, loading, hasMore, error, loadMore } = useInfiniteScroll(fetchPosts);
  const observerRef = useRef(null);

  // Create an intersection observer on the last element
  const lastElementRef = useCallback(
    (node) => {
      if (loading) return;

      // Disconnect previous observer
      if (observerRef.current) observerRef.current.disconnect();

      observerRef.current = new IntersectionObserver(
        (entries) => {
          if (entries[0].isIntersecting && hasMore) {
            loadMore();
          }
        },
        { threshold: 0.1 }
      );

      if (node) observerRef.current.observe(node);
    },
    [loading, hasMore, loadMore]
  );

  // Load initial data
  useEffect(() => {
    loadMore();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="infinite-scroll-list">
      {items.map((post, index) => {
        const isLast = index === items.length - 1;
        return (
          <article
            key={post.id}
            ref={isLast ? lastElementRef : null}
            className="post-card"
          >
            <h2>{post.title}</h2>
            <p>{post.excerpt}</p>
            <span>{post.author}</span>
          </article>
        );
      })}

      {loading && <div className="loading-spinner">Loading more...</div>}
      {error && <div className="error">Error: {error}</div>}
      {!hasMore && items.length > 0 && (
        <div className="end-message">No more posts to load</div>
      )}
    </div>
  );
}

export default InfiniteScrollList;
```

---

### Challenge 3: Build a Custom Hook (useAsync)

```jsx
import { useState, useCallback, useRef, useEffect } from "react";

function useAsync(asyncFn, immediate = false) {
  const [state, setState] = useState({
    data: null,
    loading: immediate,
    error: null,
  });

  // Track mounted state to avoid setState after unmount
  const mountedRef = useRef(true);
  // Store the latest asyncFn without causing effect re-runs
  const asyncFnRef = useRef(asyncFn);
  asyncFnRef.current = asyncFn;

  useEffect(() => {
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const execute = useCallback(async (...args) => {
    setState({ data: null, loading: true, error: null });

    try {
      const data = await asyncFnRef.current(...args);
      if (mountedRef.current) {
        setState({ data, loading: false, error: null });
      }
      return data;
    } catch (error) {
      if (mountedRef.current) {
        setState({ data: null, loading: false, error: error.message });
      }
      throw error;
    }
  }, []);

  // Run immediately on mount if requested
  useEffect(() => {
    if (immediate) {
      execute();
    }
  }, [immediate, execute]);

  return { ...state, execute };
}

// Usage examples:

// Auto-fetch on mount
function UserProfile({ userId }) {
  const { data: user, loading, error } = useAsync(
    () => fetch(`/api/users/${userId}`).then((r) => r.json()),
    true // immediate = true
  );

  if (loading) return <Spinner />;
  if (error) return <p>Error: {error}</p>;
  return <div>{user?.name}</div>;
}

// Manual trigger
function SubmitForm() {
  const { loading, error, execute: submitForm } = useAsync(async (formData) => {
    const res = await fetch("/api/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formData),
    });
    if (!res.ok) throw new Error("Submission failed");
    return res.json();
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const result = await submitForm({ name: "test" });
      console.log("Success:", result);
    } catch {
      // error is already in state
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      {error && <p className="error">{error}</p>}
      <button type="submit" disabled={loading}>
        {loading ? "Submitting..." : "Submit"}
      </button>
    </form>
  );
}
```

---

### Challenge 4: Implement Search with Debounce

```jsx
import { useState, useEffect, useCallback, useRef } from "react";

// useDebounce hook
function useDebounce(value, delay) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debouncedValue;
}

// Highlight matching text in results
function HighlightMatch({ text, query }) {
  if (!query.trim()) return <span>{text}</span>;

  const regex = new RegExp(`(${query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "gi");
  const parts = text.split(regex);

  return (
    <span>
      {parts.map((part, i) =>
        regex.test(part) ? (
          <mark key={i}>{part}</mark>
        ) : (
          <span key={i}>{part}</span>
        )
      )}
    </span>
  );
}

function SearchWithDebounce() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedIndex, setSelectedIndex] = useState(-1);

  const debouncedQuery = useDebounce(query, 300);
  const resultsRef = useRef(null);
  const abortControllerRef = useRef(null);

  // Fetch results when debounced query changes
  useEffect(() => {
    if (!debouncedQuery.trim()) {
      setResults([]);
      return;
    }

    // Cancel previous request
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    const controller = new AbortController();
    abortControllerRef.current = controller;

    async function search() {
      setLoading(true);
      setError(null);
      setSelectedIndex(-1);

      try {
        const res = await fetch(
          `/api/search?q=${encodeURIComponent(debouncedQuery)}`,
          { signal: controller.signal }
        );
        if (!res.ok) throw new Error("Search failed");
        const data = await res.json();
        setResults(data.results);
      } catch (err) {
        if (err.name !== "AbortError") {
          setError(err.message);
        }
      } finally {
        setLoading(false);
      }
    }

    search();

    return () => controller.abort();
  }, [debouncedQuery]);

  // Keyboard navigation
  const handleKeyDown = useCallback(
    (e) => {
      if (results.length === 0) return;

      switch (e.key) {
        case "ArrowDown":
          e.preventDefault();
          setSelectedIndex((prev) => Math.min(prev + 1, results.length - 1));
          break;
        case "ArrowUp":
          e.preventDefault();
          setSelectedIndex((prev) => Math.max(prev - 1, 0));
          break;
        case "Enter":
          if (selectedIndex >= 0) {
            handleSelectResult(results[selectedIndex]);
          }
          break;
        case "Escape":
          setResults([]);
          setSelectedIndex(-1);
          break;
      }
    },
    [results, selectedIndex]
  );

  const handleSelectResult = (result) => {
    setQuery(result.title);
    setResults([]);
    console.log("Selected:", result);
  };

  return (
    <div className="search-container">
      <div className="search-input-wrapper">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Search..."
          role="combobox"
          aria-expanded={results.length > 0}
          aria-haspopup="listbox"
          aria-activedescendant={
            selectedIndex >= 0 ? `result-${selectedIndex}` : undefined
          }
        />
        {loading && <span className="search-spinner" />}
      </div>

      {error && <div className="search-error">{error}</div>}

      {results.length > 0 && (
        <ul className="search-results" role="listbox" ref={resultsRef}>
          {results.map((result, index) => (
            <li
              key={result.id}
              id={`result-${index}`}
              role="option"
              aria-selected={index === selectedIndex}
              className={index === selectedIndex ? "selected" : ""}
              onClick={() => handleSelectResult(result)}
              onMouseEnter={() => setSelectedIndex(index)}
            >
              <HighlightMatch text={result.title} query={debouncedQuery} />
              {result.description && (
                <p className="result-description">{result.description}</p>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default SearchWithDebounce;
```

---

### Challenge 5: Build a Modal Component

```jsx
import { useState, useEffect, useRef, useCallback } from "react";
import { createPortal } from "react-dom";

function Modal({
  isOpen,
  onClose,
  title,
  children,
  closeOnOverlayClick = true,
  closeOnEsc = true,
  size = "medium", // "small" | "medium" | "large" | "fullscreen"
}) {
  const modalRef = useRef(null);
  const previousActiveElement = useRef(null);

  // Trap focus inside modal
  useEffect(() => {
    if (!isOpen) return;

    // Save currently focused element to restore later
    previousActiveElement.current = document.activeElement;

    // Focus the modal
    modalRef.current?.focus();

    // Prevent body scroll
    const originalOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    return () => {
      document.body.style.overflow = originalOverflow;
      // Restore focus when modal closes
      previousActiveElement.current?.focus();
    };
  }, [isOpen]);

  // Handle ESC key
  useEffect(() => {
    if (!isOpen || !closeOnEsc) return;

    const handleEsc = (e) => {
      if (e.key === "Escape") onClose();
    };

    document.addEventListener("keydown", handleEsc);
    return () => document.removeEventListener("keydown", handleEsc);
  }, [isOpen, closeOnEsc, onClose]);

  // Focus trap
  const handleTabKey = useCallback((e) => {
    if (e.key !== "Tab" || !modalRef.current) return;

    const focusableElements = modalRef.current.querySelectorAll(
      'a[href], button:not([disabled]), textarea, input, select, [tabindex]:not([tabindex="-1"])'
    );

    const firstElement = focusableElements[0];
    const lastElement = focusableElements[focusableElements.length - 1];

    if (e.shiftKey) {
      if (document.activeElement === firstElement) {
        e.preventDefault();
        lastElement.focus();
      }
    } else {
      if (document.activeElement === lastElement) {
        e.preventDefault();
        firstElement.focus();
      }
    }
  }, []);

  if (!isOpen) return null;

  const sizeStyles = {
    small: { maxWidth: "400px" },
    medium: { maxWidth: "600px" },
    large: { maxWidth: "800px" },
    fullscreen: { maxWidth: "100vw", maxHeight: "100vh", margin: 0, borderRadius: 0 },
  };

  return createPortal(
    <div
      className="modal-overlay"
      onClick={closeOnOverlayClick ? onClose : undefined}
      style={{
        position: "fixed",
        inset: 0,
        backgroundColor: "rgba(0, 0, 0, 0.5)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 1000,
      }}
    >
      <div
        ref={modalRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
        tabIndex={-1}
        onKeyDown={handleTabKey}
        onClick={(e) => e.stopPropagation()}
        className={`modal-content modal-${size}`}
        style={{
          background: "white",
          borderRadius: "8px",
          padding: "24px",
          width: "90%",
          maxHeight: "90vh",
          overflow: "auto",
          position: "relative",
          ...sizeStyles[size],
        }}
      >
        <div className="modal-header" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" }}>
          <h2 id="modal-title" style={{ margin: 0 }}>{title}</h2>
          <button
            onClick={onClose}
            aria-label="Close modal"
            style={{
              background: "none",
              border: "none",
              fontSize: "24px",
              cursor: "pointer",
              padding: "4px 8px",
            }}
          >
            &times;
          </button>
        </div>

        <div className="modal-body">{children}</div>
      </div>
    </div>,
    document.getElementById("modal-root") || document.body
  );
}

// Confirmation dialog variant
function ConfirmModal({ isOpen, onClose, onConfirm, title, message }) {
  return (
    <Modal isOpen={isOpen} onClose={onClose} title={title} size="small">
      <p>{message}</p>
      <div style={{ display: "flex", gap: "8px", justifyContent: "flex-end", marginTop: "16px" }}>
        <button onClick={onClose}>Cancel</button>
        <button
          onClick={() => {
            onConfirm();
            onClose();
          }}
          style={{ background: "#e53e3e", color: "white", border: "none", padding: "8px 16px", borderRadius: "4px" }}
        >
          Confirm
        </button>
      </div>
    </Modal>
  );
}

// Usage
function App() {
  const [showModal, setShowModal] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);

  return (
    <div>
      <button onClick={() => setShowModal(true)}>Open Modal</button>
      <button onClick={() => setShowConfirm(true)}>Delete Item</button>

      <Modal
        isOpen={showModal}
        onClose={() => setShowModal(false)}
        title="User Settings"
        size="medium"
      >
        <form>
          <label>
            Name: <input type="text" autoFocus />
          </label>
          <label>
            Email: <input type="email" />
          </label>
          <button type="submit">Save</button>
        </form>
      </Modal>

      <ConfirmModal
        isOpen={showConfirm}
        onClose={() => setShowConfirm(false)}
        onConfirm={() => console.log("Item deleted!")}
        title="Delete Item"
        message="Are you sure you want to delete this item? This action cannot be undone."
      />
    </div>
  );
}

export default App;
```

---

## Quick Reference Cheat Sheet

```
React Component Lifecycle (Functional):
  Mount:   useEffect(() => { ... }, [])
  Update:  useEffect(() => { ... }, [dep])
  Unmount: useEffect(() => { return () => cleanup }, [])
  Layout:  useLayoutEffect(() => { ... }, [])

State Update Rules:
  - Never mutate state directly
  - Use functional updates when depending on previous state
  - State updates are batched (React 18: always; React 17: only in event handlers)

Hook Dependency Array:
  []        -> runs once on mount
  [a, b]    -> runs when a or b changes
  (omitted) -> runs every render

Performance Quick Wins:
  1. React.memo for pure components
  2. useMemo for expensive calculations
  3. useCallback for stable function references
  4. React.lazy + Suspense for code splitting
  5. Virtualization for long lists
  6. Split context to reduce re-renders
```

---

*End of Chapter 2: React.js Interview Prep*
