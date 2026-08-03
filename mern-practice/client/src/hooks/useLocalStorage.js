import { useState, useCallback } from 'react';

/**
 * useLocalStorage — Custom hook for syncing state with localStorage.
 *
 * LEARNING NOTE: This hook abstracts away the boilerplate of reading
 * from and writing to localStorage. It handles:
 * - JSON serialization/deserialization
 * - Error handling (localStorage can throw if full or disabled)
 * - A clean API identical to useState
 *
 * WHY NOT JUST USE useState + useEffect?
 * You could, but this hook encapsulates the pattern so you don't
 * repeat localStorage logic everywhere. It's also more robust with
 * error handling and initial value resolution.
 *
 * USAGE:
 *   const [theme, setTheme] = useLocalStorage('theme', 'light');
 *   // Works just like useState, but persists across page reloads
 *
 * @param {string} key - The localStorage key
 * @param {*} initialValue - Default value if nothing in localStorage
 * @returns {[*, Function]} - [storedValue, setValue] — same API as useState
 */
function useLocalStorage(key, initialValue) {
  // LEARNING NOTE: We use a lazy initializer (function passed to useState).
  // This function only runs on the first render, NOT on every re-render.
  // This is important because reading from localStorage is synchronous I/O.
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const item = window.localStorage.getItem(key);
      // Parse stored JSON or return initialValue if nothing stored
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      // If localStorage is unavailable or JSON parse fails, use default
      console.error(`Error reading localStorage key "${key}":`, error);
      return initialValue;
    }
  });

  // LEARNING NOTE: useCallback memoizes this function so it has a stable
  // reference. Without it, any component receiving setValue as a prop
  // would re-render unnecessarily because the function reference changes.
  const setValue = useCallback(
    (value) => {
      try {
        // Allow value to be a function (same API as useState)
        const valueToStore =
          value instanceof Function ? value(storedValue) : value;
        setStoredValue(valueToStore);
        window.localStorage.setItem(key, JSON.stringify(valueToStore));
      } catch (error) {
        console.error(`Error setting localStorage key "${key}":`, error);
      }
    },
    [key, storedValue]
  );

  return [storedValue, setValue];
}

export default useLocalStorage;
