import { useCallback, useEffect, useReducer, useRef } from 'react';

interface FetchState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

type FetchAction<T> =
  | { type: 'FETCH_START' }
  | { type: 'FETCH_SUCCESS'; payload: T }
  | { type: 'FETCH_ERROR'; payload: string };

function fetchReducer<T>(state: FetchState<T>, action: FetchAction<T>): FetchState<T> {
  switch (action.type) {
    case 'FETCH_START':
      return { ...state, loading: true, error: null };
    case 'FETCH_SUCCESS':
      return { data: action.payload, loading: false, error: null };
    case 'FETCH_ERROR':
      return { ...state, loading: false, error: action.payload };
  }
}

export function useFetch<T>(url: string, immediate = true) {
  const [state, dispatch] = useReducer(fetchReducer<T>, {
    data: null,
    loading: immediate,
    error: null,
  });

  const abortRef = useRef<AbortController | null>(null);

  const execute = useCallback(async () => {
    abortRef.current?.abort();
    abortRef.current = new AbortController();

    dispatch({ type: 'FETCH_START' });

    try {
      const response = await fetch(url, { signal: abortRef.current.signal });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const json = (await response.json()) as T;
      dispatch({ type: 'FETCH_SUCCESS', payload: json });
    } catch (err) {
      if (err instanceof Error && err.name !== 'AbortError') {
        dispatch({ type: 'FETCH_ERROR', payload: err.message });
      }
    }
  }, [url]);

  useEffect(() => {
    if (immediate) execute();
    return () => abortRef.current?.abort();
  }, [execute, immediate]);

  return { ...state, refetch: execute };
}
