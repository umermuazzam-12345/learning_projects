import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { TaskProvider } from './context/TaskContext';
import Layout from './components/layout/Layout';
import ProtectedRoute from './components/layout/ProtectedRoute';
import RoleRoute from './components/layout/RoleRoute';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import TaskListPage from './pages/TaskListPage';
import TaskDetailPage from './pages/TaskDetailPage';
import ProfilePage from './pages/ProfilePage';
import AdminPage from './pages/AdminPage';
import NotFoundPage from './pages/NotFoundPage';
import './App.css';

/**
 * LEARNING NOTE: Route Configuration Pattern.
 *
 * React Router v6 uses <Routes> and <Route> elements.
 * Key concepts:
 *
 * 1. NESTED ROUTES: Routes can be nested. The parent renders an <Outlet>
 *    where child routes render. We're not using nesting here — instead
 *    we use the Layout wrapper pattern.
 *
 * 2. PROTECTED ROUTES: Wrap route elements in ProtectedRoute, which
 *    checks authentication before rendering.
 *
 * 3. REDIRECT: Navigate component with `replace` replaces the current
 *    history entry so the user can't "back" into the redirect.
 *
 * 4. CATCH-ALL: The "*" path matches unmatched URLs → 404 page.
 *
 * PROVIDER NESTING ORDER MATTERS:
 * AuthProvider → TaskProvider → Routes
 * TaskProvider needs auth context (for the token in API calls),
 * so AuthProvider must wrap TaskProvider.
 */

/**
 * HomeRedirect — Redirects / based on auth state.
 * Extracted as a component because we need the useAuth hook,
 * which requires being inside AuthProvider.
 */
function HomeRedirect() {
  const { isAuthenticated, loading } = useAuth();

  if (loading) return null; // Don't redirect while checking auth

  return isAuthenticated ? (
    <Navigate to="/dashboard" replace />
  ) : (
    <Navigate to="/login" replace />
  );
}

function App() {
  return (
    <AuthProvider>
      <TaskProvider>
        <Routes>
          {/* Public routes — no auth required */}
          <Route path="/" element={<HomeRedirect />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          {/* Protected routes — auth required, wrapped in Layout */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Layout>
                  <DashboardPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/tasks"
            element={
              <ProtectedRoute>
                <Layout>
                  <TaskListPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/tasks/:id"
            element={
              <ProtectedRoute>
                <Layout>
                  <TaskDetailPage />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <Layout>
                  <ProfilePage />
                </Layout>
              </ProtectedRoute>
            }
          />

          {/* Admin-only route — auth + role check */}
          <Route
            path="/admin"
            element={
              <ProtectedRoute>
                <RoleRoute allowedRoles={['admin']}>
                  <Layout>
                    <AdminPage />
                  </Layout>
                </RoleRoute>
              </ProtectedRoute>
            }
          />

          {/* 404 Catch-all route */}
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </TaskProvider>
    </AuthProvider>
  );
}

export default App;
