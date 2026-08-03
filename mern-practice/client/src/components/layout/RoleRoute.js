import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import Spinner from '../common/Spinner';

/**
 * RoleRoute — Renders children only if the current user's role is
 * in `allowedRoles`. Otherwise redirects to /dashboard.
 *
 * LEARNING NOTE: This is a CLIENT-side check for UX only. It hides
 * UI from users who shouldn't see it. Real security is enforced by
 * the SERVER (the `authorize` middleware on admin routes). Anyone who
 * tampered with their JWT or directly hit the API would still be
 * blocked by the backend.
 *
 * Always pair client-side guards with server-side checks. The client
 * is just for UX; the server is the source of truth.
 *
 * USAGE:
 *   <ProtectedRoute>
 *     <RoleRoute allowedRoles={['admin']}>
 *       <AdminPage />
 *     </RoleRoute>
 *   </ProtectedRoute>
 *
 * Note: RoleRoute should be NESTED inside ProtectedRoute. ProtectedRoute
 * checks "are you logged in?", then RoleRoute checks "are you the right
 * kind of user?". Keeping them separate respects the auth/authz split.
 */
function RoleRoute({ children, allowedRoles }) {
  const { user, loading } = useAuth();

  // Wait for user data before deciding — otherwise we'd redirect on
  // first render before the user is loaded.
  if (loading || !user) return <Spinner />;

  if (!allowedRoles.includes(user.role)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
}

export default RoleRoute;
