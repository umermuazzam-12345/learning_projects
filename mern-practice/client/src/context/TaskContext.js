import React, { createContext, useReducer, useContext, useCallback } from 'react';
import api from '../utils/api';

/**
 * TaskContext — Global task state management.
 *
 * LEARNING NOTE: This follows the same Context + useReducer pattern
 * as AuthContext. For a larger app, you might reach for Redux Toolkit
 * or Zustand, but for this size, Context is perfect.
 *
 * KEY PATTERN: Separation of "server state" vs "UI state".
 * - tasks, task, pagination = server state (data from API)
 * - loading, error, filters = UI/client state
 * In production apps, you might use React Query or SWR for server state
 * and Context only for UI state. But this pattern teaches the fundamentals.
 */

// ---------- Action Types ----------
const GET_TASKS = 'GET_TASKS';
const GET_TASK = 'GET_TASK';
const CREATE_TASK = 'CREATE_TASK';
const UPDATE_TASK = 'UPDATE_TASK';
const DELETE_TASK = 'DELETE_TASK';
const TASK_ERROR = 'TASK_ERROR';
const SET_LOADING = 'SET_LOADING';
const SET_FILTERS = 'SET_FILTERS';
const CLEAR_TASK = 'CLEAR_TASK';

// ---------- Initial State ----------
const initialState = {
  tasks: [],
  task: null, // Single task for detail view
  pagination: {
    page: 1,
    totalPages: 1,
    total: 0,
    limit: 10,
  },
  loading: false,
  error: null,
  filters: {
    search: '',
    status: '',
    priority: '',
    sortBy: 'createdAt',
    sortOrder: 'desc',
  },
  stats: null,
};

// ---------- Reducer ----------
function taskReducer(state, action) {
  switch (action.type) {
    case GET_TASKS:
      return {
        ...state,
        tasks: action.payload.tasks,
        pagination: action.payload.pagination || state.pagination,
        loading: false,
        error: null,
      };

    case GET_TASK:
      return {
        ...state,
        task: action.payload,
        loading: false,
        error: null,
      };

    case CREATE_TASK:
      return {
        ...state,
        // Add new task to the beginning of the list
        tasks: [action.payload, ...state.tasks],
        loading: false,
        error: null,
      };

    case UPDATE_TASK:
      return {
        ...state,
        // Replace the updated task in the array
        // LEARNING NOTE: .map() is the idiomatic way to update one
        // item in an array immutably. Never use splice or direct index
        // assignment — those mutate the original array.
        tasks: state.tasks.map((t) =>
          t._id === action.payload._id ? action.payload : t
        ),
        task:
          state.task?._id === action.payload._id
            ? action.payload
            : state.task,
        loading: false,
        error: null,
      };

    case DELETE_TASK:
      return {
        ...state,
        // Remove deleted task from array
        tasks: state.tasks.filter((t) => t._id !== action.payload),
        task: state.task?._id === action.payload ? null : state.task,
        loading: false,
        error: null,
      };

    case TASK_ERROR:
      return {
        ...state,
        error: action.payload,
        loading: false,
      };

    case SET_LOADING:
      return {
        ...state,
        loading: true,
      };

    case SET_FILTERS:
      return {
        ...state,
        filters: {
          ...state.filters,
          ...action.payload,
        },
      };

    case CLEAR_TASK:
      return {
        ...state,
        task: null,
      };

    default:
      return state;
  }
}

// ---------- Context ----------
const TaskContext = createContext();

// ---------- Provider Component ----------
export function TaskProvider({ children }) {
  const [state, dispatch] = useReducer(taskReducer, initialState);

  /**
   * getTasks — Fetch tasks with current filters and pagination.
   *
   * LEARNING NOTE: useCallback prevents this function from being
   * recreated on every render. The empty dependency array means it
   * never changes. We read filters from the state parameter to avoid
   * stale closures.
   */
  const getTasks = useCallback(async (params = {}) => {
    try {
      dispatch({ type: SET_LOADING });

      // Build query string from params
      const queryParams = new URLSearchParams();
      Object.entries(params).forEach(([key, value]) => {
        if (value !== '' && value !== undefined && value !== null) {
          queryParams.append(key, value);
        }
      });

      const res = await api.get(`/tasks?${queryParams.toString()}`);
      dispatch({
        type: GET_TASKS,
        payload: {
          tasks: res.data.data || res.data.tasks || [],
          pagination: res.data.pagination || {
            page: res.data.page || 1,
            totalPages: res.data.totalPages || 1,
            total: res.data.total || 0,
            limit: res.data.limit || 10,
          },
        },
      });
    } catch (err) {
      dispatch({
        type: TASK_ERROR,
        payload: err.response?.data?.message || 'Failed to fetch tasks',
      });
    }
  }, []);

  const getTask = useCallback(async (id) => {
    try {
      dispatch({ type: SET_LOADING });
      const res = await api.get(`/tasks/${id}`);
      dispatch({
        type: GET_TASK,
        payload: res.data.data || res.data,
      });
    } catch (err) {
      dispatch({
        type: TASK_ERROR,
        payload: err.response?.data?.message || 'Failed to fetch task',
      });
    }
  }, []);

  const createTask = useCallback(async (taskData) => {
    try {
      dispatch({ type: SET_LOADING });
      const res = await api.post('/tasks', taskData);
      dispatch({
        type: CREATE_TASK,
        payload: res.data.data || res.data,
      });
      return res.data.data || res.data;
    } catch (err) {
      dispatch({
        type: TASK_ERROR,
        payload: err.response?.data?.message || 'Failed to create task',
      });
      throw err;
    }
  }, []);

  const updateTask = useCallback(async (id, taskData) => {
    try {
      dispatch({ type: SET_LOADING });
      const res = await api.put(`/tasks/${id}`, taskData);
      dispatch({
        type: UPDATE_TASK,
        payload: res.data.data || res.data,
      });
      return res.data.data || res.data;
    } catch (err) {
      dispatch({
        type: TASK_ERROR,
        payload: err.response?.data?.message || 'Failed to update task',
      });
      throw err;
    }
  }, []);

  const deleteTask = useCallback(async (id) => {
    try {
      dispatch({ type: SET_LOADING });
      await api.delete(`/tasks/${id}`);
      dispatch({ type: DELETE_TASK, payload: id });
    } catch (err) {
      dispatch({
        type: TASK_ERROR,
        payload: err.response?.data?.message || 'Failed to delete task',
      });
      throw err;
    }
  }, []);

  const getTaskStats = useCallback(async () => {
    try {
      const res = await api.get('/tasks/stats');
      return res.data.data || res.data;
    } catch (err) {
      console.error('Failed to fetch task stats:', err);
      return null;
    }
  }, []);

  const setFilters = useCallback((newFilters) => {
    dispatch({ type: SET_FILTERS, payload: newFilters });
  }, []);

  const clearTask = useCallback(() => {
    dispatch({ type: CLEAR_TASK });
  }, []);

  return (
    <TaskContext.Provider
      value={{
        ...state,
        getTasks,
        getTask,
        createTask,
        updateTask,
        deleteTask,
        getTaskStats,
        setFilters,
        clearTask,
      }}
    >
      {children}
    </TaskContext.Provider>
  );
}

/**
 * useTask — Custom hook for consuming TaskContext.
 */
export function useTask() {
  const context = useContext(TaskContext);
  if (!context) {
    throw new Error('useTask must be used within a TaskProvider');
  }
  return context;
}

export default TaskContext;
