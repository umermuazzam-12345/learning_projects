import { useState, useEffect } from 'react';

/**
 * useDebounce — Custom hook that debounces a value.
 *
 * LEARNING NOTE: Debouncing delays updating a value until the user
 * stops changing it for a specified time. This is essential for search
 * inputs — without it, you'd fire an API call on every keystroke.
 *
 * HOW IT WORKS:
 * 1. User types "hello" — value changes on each keystroke
 * 2. Each change resets the timer (clears previous setTimeout)
 * 3. Only after `delay` ms of no changes does debouncedValue update
 * 4. Components watching debouncedValue only react to the final value
 *
 * USAGE:
 *   const [search, setSearch] = useState('');
 *   const debouncedSearch = useDebounce(search, 500);
 *
 *   useEffect(() => {
 *     // This only fires 500ms after the user stops typing
 *     fetchResults(debouncedSearch);
 *   }, [debouncedSearch]);
 *
 * @param {*} value - The value to debounce
 * @param {number} delay - Delay in milliseconds (default: 500ms)
 * @returns {*} The debounced value
 */
function useDebounce(value, delay = 500) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    // Set a timer to update the debounced value after the delay
    const timer = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    // LEARNING NOTE: The cleanup function runs when:
    // 1. The component unmounts, OR
    // 2. The effect re-runs (value or delay changed)
    // This is how we "reset the timer" on each keystroke.
    return () => {
      clearTimeout(timer);
    };
  }, [value, delay]);

  return debouncedValue;
}

export default useDebounce;
