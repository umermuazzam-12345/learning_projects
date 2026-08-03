import React, { createContext, useReducer, useContext, useEffect, useCallback } from 'react';
import api from '../utils/api';

/**
 * AuthContext — Global authentication state management.
 *
 * LEARNING NOTE: Why useReducer instead of useState?
 *
 * 1. COMPLEX STATE LOGIC: Auth state has multiple related fields
 *    (user, token, isAuthenticated, loading). With useState, you'd
 *    need 4 separate setState calls that might get out of sync.
 *    useReducer updates them atomically in one dispatch.
 *
 * 2. PREDICTABLE STATE TRANSITIONS: Each action (LOGIN_SUCCESS,
 *    LOGOUT, etc.) maps to a specific state shape. This makes
 *    debugging easier — you can log actions and see exactly what
 *    happened.
 *
 * 3. SEPARATION OF CONCERNS: The reducer is a pure function.
 *    It takes state + action and returns new state. No side effects.
 *    The action creators (login, register, etc.) handle the async
 *    side effects and dispatch actions to the reducer.
 *
 * PATTERN: Context + useReducer is React's built-in alternative to
 * Redux for app-level state management. For most apps, it's sufficient.
 */

// ---------- Action Types ----------
const LOGIN_SUCCESS = 'LOGIN_SUCCESS';
const REGISTER_SUCCESS = 'REGISTER_SUCCESS';
const LOGOUT = 'LOGOUT';
const AUTH_ERROR = 'AUTH_ERROR';
const USER_LOADED = 'USER_LOADED';
const SET_LOADING = 'SET_LOADING';

// ---------- Initial State ----------
const initialState = {
  user: null,
  token: localStorage.getItem('token'), // Persist across page reloads
  isAuthenticated: false,
  loading: true, // Start as true so we check for existing token on mount
  error: null,
};

// ---------- Reducer ----------
/**
 * LEARNING NOTE: A reducer is a pure function: (state, action) => newState.
 * NEVER mutate state directly. Always return a NEW object.
 * The spread operator (...state) copies existing state, then we override
 * specific fields.
 */
function authReducer(state, action) {
  switch (action.type) {
    case USER_LOADED:
      return {
        ...state,
        user: action.payload,
        isAuthenticated: true,
        loading: false,
        error: null,
      };

    case LOGIN_SUCCESS:
    case REGISTER_SUCCESS:
      // Store token in localStorage for persistence
      localStorage.setItem('token', action.payload.token);
      return {
        ...state,
        user: action.payload.user,
        token: action.payload.token,
        isAuthenticated: true,
        loading: false,
        error: null,
      };

    case AUTH_ERROR:
    case LOGOUT:
      // Clear everything on logout or auth failure
      localStorage.removeItem('token');
      return {
        ...state,
        user: null,
        token: null,
        isAuthenticated: false,
        loading: false,
        error: action.type === AUTH_ERROR ? action.payload : null,
      };

    case SET_LOADING:
      return {
        ...state,
        loading: true,
      };

    default:
      return state;
  }
}

// ---------- Context ----------
const AuthContext = createContext();

// ---------- Provider Component ----------
/**
 * AuthProvider wraps the app and provides auth state + functions to all children.
 *
 * LEARNING NOTE: The Provider pattern. Any component inside <AuthProvider>
 * can access auth state via useAuth() hook, without prop drilling.
 */
export function AuthProvider({ children }) {
  const [state, dispatch] = useReducer(authReducer, initialState);

  /**
   * loadUser — Fetch current user data using stored JWT token.
   *
   * LEARNING NOTE: useCallback memoizes this function. Without it,
   * loadUser would be a new function reference on every render,
   * causing useEffect loops if passed as a dependency.
   */
  const loadUser = useCallback(async () => {
    // If no token exists, don't try to load
    if (!localStorage.getItem('token')) {
      dispatch({ type: AUTH_ERROR });
      return;
    }

    // Don't dispatch SET_LOADING here — initial state already has
    // loading:true on mount, and subsequent calls (e.g. after profile
    // update) shouldn't flicker the global ProtectedRoute spinner.
    try {
      const res = await api.get('/auth/me');
      dispatch({ type: USER_LOADED, payload: res.data.data });
    } catch (err) {
      dispatch({
        type: AUTH_ERROR,
        payload: err.response?.data?.message || 'Authentication failed',
      });
    }
  }, []);

  /**
   * LEARNING NOTE: useEffect with empty dependency array runs once on mount.
   * This checks if user has a valid token when the app first loads,
   * restoring their session without requiring re-login.
   */
  useEffect(() => {
    loadUser();
  }, [loadUser]);

  // ---------- Auth Actions ----------
  const login = async (email, password) => {
    try {
      dispatch({ type: SET_LOADING });
      const res = await api.post('/auth/login', { email, password });
      dispatch({ type: LOGIN_SUCCESS, payload: res.data });
    } catch (err) {
      dispatch({
        type: AUTH_ERROR,
        payload: err.response?.data?.message || 'Login failed',
      });
      // Re-throw so the component can handle it (show error, etc.)
      throw err;
    }
  };

  const register = async (name, email, password) => {
    try {
      dispatch({ type: SET_LOADING });
      const res = await api.post('/auth/register', { name, email, password });
      dispatch({ type: REGISTER_SUCCESS, payload: res.data });
    } catch (err) {
      dispatch({
        type: AUTH_ERROR,
        payload: err.response?.data?.message || 'Registration failed',
      });
      throw err;
    }
  };

  const logout = useCallback(() => {
    dispatch({ type: LOGOUT });
  }, []);

  /**
   * LEARNING NOTE: The value prop is what consumers receive.
   * We spread state so components can destructure individual fields,
   * and also provide the action functions.
   */
  return (
    <AuthContext.Provider
      value={{
        ...state,
        login,
        register,
        logout,
        loadUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

/**
 * useAuth — Custom hook for consuming AuthContext.
 *
 * LEARNING NOTE: Custom hooks that wrap useContext are a best practice.
 * Benefits:
 * 1. Cleaner imports: useAuth() vs useContext(AuthContext)
 * 2. Error checking: throws if used outside provider
 * 3. Encapsulation: consumers don't need to import AuthContext directly
 */
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

export default AuthContext;
