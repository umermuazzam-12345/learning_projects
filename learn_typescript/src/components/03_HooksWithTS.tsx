import { useState, useRef, useReducer, useMemo, useCallback } from "react";
import type { TodoItem, TodoState, TodoAction } from "../types";

// ============================================================
// 📘 LESSON 3: REACT HOOKS WITH TYPESCRIPT
// ============================================================
// Every React hook has TypeScript support. Some hooks need
// explicit type parameters, others infer types automatically.
// This lesson covers: useState, useRef, useReducer, useMemo, useCallback
// ============================================================

// ============================================================
// CONCEPT: useReducer with TypeScript
// ============================================================
// useReducer needs two types: State and Action.
// We defined TodoState and TodoAction in our types file.
// The reducer function is fully type-safe!

// The reducer function — TypeScript enforces:
// 1. "state" must be TodoState
// 2. "action" must be one of the TodoAction union members
// 3. Return type must be TodoState
function todoReducer(state: TodoState, action: TodoAction): TodoState {
  // 🔑 DISCRIMINATED UNION IN ACTION!
  // When you switch on action.type, TypeScript NARROWS the type.
  // Inside case "ADD_TODO", it knows action.payload is string.
  // Inside case "TOGGLE_TODO", it knows action.payload is number.
  switch (action.type) {
    case "ADD_TODO":
      // Here, action.payload is narrowed to STRING
      return {
        ...state,
        todos: [
          ...state.todos,
          {
            id: Date.now(),
            text: action.payload, // TypeScript knows this is string
            completed: false,
          },
        ],
      };

    case "TOGGLE_TODO":
      // Here, action.payload is narrowed to NUMBER
      return {
        ...state,
        todos: state.todos.map((todo) =>
          todo.id === action.payload // TypeScript knows this is number
            ? { ...todo, completed: !todo.completed }
            : todo
        ),
      };

    case "DELETE_TODO":
      return {
        ...state,
        todos: state.todos.filter((todo) => todo.id !== action.payload),
      };

    case "SET_FILTER":
      // Here, action.payload is narrowed to "all" | "active" | "completed"
      return { ...state, filter: action.payload };

    default:
      // 🔑 EXHAUSTIVENESS CHECK with "never"
      // If you add a new action type but forget to handle it here,
      // TypeScript will show an error on this line!
      const _exhaustiveCheck: never = action;
      return _exhaustiveCheck;
  }
}

export function HooksWithTSDemo() {
  // ============================================================
  // CONCEPT: useState with TypeScript
  // ============================================================

  // --- PATTERN 1: Type is INFERRED from initial value ---
  // TypeScript automatically knows "count" is a number
  const [count, setCount] = useState(0);
  // setCount("hello") would be an ERROR — TypeScript expects number!

  // --- PATTERN 2: Explicit type with GENERIC ---
  // Use <Type> when the initial value doesn't tell the full story.
  // Example: starts as null, but will later hold a User
  const [selectedTodo, setSelectedTodo] = useState<TodoItem | null>(null);
  // 🔑 Without <TodoItem | null>, TypeScript would infer "null" only.
  // The generic tells TS: "this will be TodoItem OR null".

  // --- PATTERN 3: Complex state with explicit type ---
  const [tags, setTags] = useState<string[]>([]);
  // Even though [] could be inferred, <string[]> makes intent clear.
  // Without it, TypeScript infers "never[]" which is useless!

  // ============================================================
  // CONCEPT: useRef with TypeScript
  // ============================================================

  // --- PATTERN 1: Ref for a DOM element ---
  // useRef<HTMLInputElement>(null) — the generic tells TypeScript
  // what kind of HTML element this ref will point to.
  const inputRef = useRef<HTMLInputElement>(null);
  // 🔑 inputRef.current is typed as HTMLInputElement | null
  // You must null-check before using: inputRef.current?.focus()

  // --- PATTERN 2: Ref as a mutable value (not for DOM) ---
  // When you pass a non-null initial value, useRef acts like
  // an instance variable that persists across renders.
  const renderCountRef = useRef<number>(0);
  // 🔑 renderCountRef.current is typed as number (no null check needed)
  renderCountRef.current += 1;

  // ============================================================
  // CONCEPT: useReducer with TypeScript (using our reducer above)
  // ============================================================
  const initialState: TodoState = {
    todos: [
      { id: 1, text: "Learn TypeScript basics", completed: true },
      { id: 2, text: "Use TypeScript in React", completed: false },
      { id: 3, text: "Build a real project", completed: false },
    ],
    filter: "all",
  };

  // 🔑 useReducer infers types from the reducer function signature.
  // "state" is TodoState, "dispatch" accepts TodoAction.
  const [state, dispatch] = useReducer(todoReducer, initialState);

  // ============================================================
  // CONCEPT: useMemo with TypeScript
  // ============================================================
  // useMemo infers the return type from the callback.
  // Here, filteredTodos is automatically typed as TodoItem[].
  const filteredTodos = useMemo<TodoItem[]>(() => {
    // 🔑 The generic <TodoItem[]> is optional here (TypeScript can infer it)
    // but it's useful for documentation and catching errors.
    switch (state.filter) {
      case "active":
        return state.todos.filter((t) => !t.completed);
      case "completed":
        return state.todos.filter((t) => t.completed);
      default:
        return state.todos;
    }
  }, [state.todos, state.filter]);

  // ============================================================
  // CONCEPT: useCallback with TypeScript
  // ============================================================
  // useCallback also infers the type from the function.
  // Here we type the parameter explicitly for clarity.
  const handleAddTodo = useCallback(
    (text: string): void => {
      // 🔑 TypeScript ensures the dispatched action matches TodoAction.
      // Try changing "ADD_TODO" to "INVALID" — you'll get an error!
      dispatch({ type: "ADD_TODO", payload: text });
    },
    [dispatch]
  );

  // Handler for adding a new todo via the input
  const handleAddClick = () => {
    if (inputRef.current && inputRef.current.value.trim()) {
      handleAddTodo(inputRef.current.value.trim());
      inputRef.current.value = "";
      inputRef.current.focus();
    }
  };

  return (
    <section>
      <h2>Lesson 3: React Hooks with TypeScript</h2>
      <p className="lesson-desc">
        Every React hook supports TypeScript generics. Use them when TypeScript
        can't infer the correct type from the initial value.
      </p>

      {/* --- useState Demo --- */}
      <div className="example-box">
        <h4>useState&lt;number&gt; — Type inferred from initial value</h4>
        <p>Count: {count}</p>
        <button className="demo-btn" onClick={() => setCount((c) => c + 1)}>
          Increment
        </button>
        <button className="demo-btn" onClick={() => setCount(0)}>
          Reset
        </button>
      </div>

      {/* --- useRef Demo --- */}
      <div className="example-box">
        <h4>useRef&lt;HTMLInputElement&gt; — Ref for DOM elements</h4>
        <p>
          This component has rendered{" "}
          <strong>{renderCountRef.current} times</strong> (tracked via useRef).
        </p>
        <input
          ref={inputRef}
          type="text"
          placeholder="Type a new todo and click Add..."
          className="demo-input"
          onKeyDown={(e) => {
            if (e.key === "Enter") handleAddClick();
          }}
        />
        <button className="demo-btn" onClick={handleAddClick}>
          Add Todo
        </button>
      </div>

      {/* --- useReducer + useMemo Demo --- */}
      <div className="example-box">
        <h4>useReducer&lt;TodoState, TodoAction&gt; + useMemo</h4>

        {/* Filter buttons */}
        <div style={{ marginBottom: "12px" }}>
          {(["all", "active", "completed"] as const).map((filter) => (
            // 🔑 "as const" makes the array readonly with literal types
            // Without it, filter would be typed as "string", not the union type
            <button
              key={filter}
              className="demo-btn"
              style={{
                opacity: state.filter === filter ? 1 : 0.5,
              }}
              onClick={() => dispatch({ type: "SET_FILTER", payload: filter })}
            >
              {filter.charAt(0).toUpperCase() + filter.slice(1)}
            </button>
          ))}
        </div>

        {/* Todo list */}
        <ul style={{ listStyle: "none", padding: 0 }}>
          {filteredTodos.map((todo: TodoItem) => (
            <li
              key={todo.id}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "8px",
                padding: "4px 0",
              }}
            >
              <input
                type="checkbox"
                checked={todo.completed}
                onChange={() =>
                  dispatch({ type: "TOGGLE_TODO", payload: todo.id })
                }
              />
              <span
                style={{
                  textDecoration: todo.completed ? "line-through" : "none",
                  flex: 1,
                }}
              >
                {todo.text}
              </span>
              <button
                onClick={() =>
                  dispatch({ type: "DELETE_TODO", payload: todo.id })
                }
                style={{
                  color: "#ef4444",
                  background: "none",
                  border: "none",
                  cursor: "pointer",
                }}
              >
                ✕
              </button>
            </li>
          ))}
        </ul>

        {/* Selected todo (useState<TodoItem | null>) */}
        <div style={{ marginTop: "12px" }}>
          <button
            className="demo-btn"
            onClick={() =>
              setSelectedTodo(filteredTodos[0] ?? null)
            }
          >
            Select First Todo
          </button>
          {selectedTodo && (
            <p>
              Selected: <strong>{selectedTodo.text}</strong>
            </p>
          )}
        </div>
      </div>

      {/* --- useState<string[]> Demo --- */}
      <div className="example-box">
        <h4>useState&lt;string[]&gt; — Array state</h4>
        <div>
          {["React", "TypeScript", "Vite"].map((tag) => (
            <button
              key={tag}
              className="demo-btn"
              style={{
                opacity: tags.includes(tag) ? 1 : 0.5,
              }}
              onClick={() =>
                setTags((prev) =>
                  prev.includes(tag)
                    ? prev.filter((t) => t !== tag)
                    : [...prev, tag]
                )
              }
            >
              {tags.includes(tag) ? "✓ " : ""}{tag}
            </button>
          ))}
        </div>
        <p>Selected tags: {tags.length > 0 ? tags.join(", ") : "none"}</p>
      </div>
    </section>
  );
}
