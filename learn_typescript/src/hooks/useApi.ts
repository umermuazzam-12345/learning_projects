import { useState, useEffect, useCallback } from "react";
import type { ApiResponse } from "../types";

// ============================================================
// 📘 LESSON 6: CUSTOM HOOKS WITH TYPESCRIPT
// ============================================================
// Custom hooks in TypeScript follow the same rules as functions:
// - Type the parameters
// - Type the return value
// - Use generics when the hook should work with any data type
// ============================================================

// ============================================================
// HOOK 1: useApi — Generic API fetching hook
// ============================================================
// This hook is GENERIC (<T>) — it works with any response type!
// When you call useApi<User[]>(...), T becomes User[].

export function useApi<T>(url: string) {
  // 🔑 ApiResponse<T> is our discriminated union:
  // { status: "loading" } | { status: "success"; data: T } | { status: "error"; error: string }
  const [response, setResponse] = useState<ApiResponse<T>>({
    status: "loading",
  });

  const fetchData = useCallback(async () => {
    setResponse({ status: "loading" });

    try {
      const res = await fetch(url);

      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }

      // 🔑 "await res.json() as T" is a type assertion.
      // We're telling TypeScript: "trust me, this JSON matches type T".
      // In production, you'd want to validate this with a library like Zod.
      const data: T = await res.json();
      setResponse({ status: "success", data });
    } catch (err) {
      // 🔑 "err" is typed as "unknown" in TypeScript (since TS 4.4).
      // You need to narrow it before accessing properties like .message
      const errorMessage =
        err instanceof Error ? err.message : "An unknown error occurred";
      setResponse({ status: "error", error: errorMessage });
    }
  }, [url]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // 🔑 Return type is inferred as { response: ApiResponse<T>; refetch: () => Promise<void> }
  // TypeScript automatically figures out the return type from what we return!
  return { response, refetch: fetchData };
}

// ============================================================
// HOOK 2: useLocalStorage — Generic localStorage hook
// ============================================================
// This hook persists state to localStorage, typed with generics.

export function useLocalStorage<T>(
  key: string,
  initialValue: T
): [T, (value: T | ((prev: T) => T)) => void] {
  // 🔑 The return type is explicitly typed as a TUPLE:
  // [T, setter function]
  // The setter accepts either a direct value or a callback (like useState).
  // Without explicit return type, TypeScript would infer (T | Function)[] — too loose!

  const [storedValue, setStoredValue] = useState<T>(() => {
    // 🔑 Lazy initializer — this function runs ONCE on first render.
    try {
      const item = window.localStorage.getItem(key);
      // If item exists in localStorage, parse it; otherwise use initialValue
      return item !== null ? (JSON.parse(item) as T) : initialValue;
    } catch {
      return initialValue;
    }
  });

  // Wrapped setter that also writes to localStorage
  const setValue = (value: T | ((prev: T) => T)) => {
    // 🔑 TYPE GUARD: Check if value is a function (updater pattern).
    // "value instanceof Function" narrows the type so TypeScript knows
    // we can safely call value(storedValue).
    const valueToStore =
      value instanceof Function ? value(storedValue) : value;
    setStoredValue(valueToStore);
    window.localStorage.setItem(key, JSON.stringify(valueToStore));
  };

  return [storedValue, setValue];
}

// ============================================================
// HOOK 3: useDebounce — Generic debounce hook
// ============================================================
// Delays updating a value until the user stops changing it.
// Common use case: search input that waits for typing to stop.

export function useDebounce<T>(value: T, delayMs: number): T {
  // 🔑 Generic <T> means this works with string, number, object, anything!
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    // 🔑 setTimeout returns NodeJS.Timeout or number depending on environment.
    // TypeScript handles this automatically.
    const timer = setTimeout(() => {
      setDebouncedValue(value);
    }, delayMs);

    // Cleanup: cancel the timeout if value changes before delay expires
    return () => clearTimeout(timer);
  }, [value, delayMs]);

  return debouncedValue;
}

// ============================================================
// HOOK 4: useToggle — Simple typed toggle hook
// ============================================================
// Returns a boolean state and a function to toggle it.

export function useToggle(
  initialValue: boolean = false
): [boolean, () => void] {
  // 🔑 Return type is a TUPLE [boolean, () => void]
  // Without explicit typing, TypeScript would infer (boolean | (() => void))[]
  // which would require type assertions when destructuring!
  const [value, setValue] = useState(initialValue);
  const toggle = () => setValue((prev) => !prev);
  return [value, toggle];
}
