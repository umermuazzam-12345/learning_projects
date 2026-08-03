import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import Spinner from '../common/Spinner';

/**
 * ProtectedRoute — Wraps routes that require authentication.
 *
 * LEARNING NOTE: Route protection pattern in React Router v6.
 *
 * In React Router v5, you'd use <Route render={...}> with a custom check.
 * In v6, you wrap the element in a guard component like this one.
 *
 * HOW IT WORKS:
 * 1. Check if auth state is still loading (e.g., verifying token on mount)
 *    → Show spinner to avoid flashing the login page
 * 2. If not authenticated → Redirect to /login
 * 3. If authenticated → Render the children (the protected page)
 *
 * USAGE in App.js:
 *   <Route path="/dashboard" element={
 *     <ProtectedRoute>
 *       <Layout><DashboardPage /></Layout>
 *     </ProtectedRoute>
 *   } />
 *
 * @param {React.ReactNode} children - The protected page component
 */
function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();

  // LEARNING NOTE: Show spinner while checking auth status.
  // This prevents the flash of login page when the user has a valid
  // token but we haven't verified it yet (loadUser is in progress).
  if (loading) {
    return (
      <div className="protected-route-loading">
        <Spinner size="large" />
      </div>
    );
  }

  // LEARNING NOTE: Navigate replaces the current history entry
  // (replace prop) so pressing back doesn't loop back to this redirect.
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return children;
}

export default ProtectedRoute;
