import React, { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../utils/api';
import Spinner from '../components/common/Spinner';
import Alert from '../components/common/Alert';
import Modal from '../components/common/Modal';

/**
 * AdminPage — System administration panel.
 *
 * LEARNING NOTE: Why this page is self-contained (no shared context):
 * Admin data isn't needed across the rest of the app, so we don't put
 * it in a context. Local state is fine. Putting EVERYTHING in context
 * is a common over-abstraction — only lift state when multiple
 * components actually need it.
 *
 * Demonstrates:
 * - Tab-style local UI state
 * - Multiple parallel API calls (Promise.all in fetchAll)
 * - Optimistic UI for role updates
 * - Confirmation modal pattern for destructive actions
 */
function AdminPage() {
  const { user: currentUser } = useAuth();
  const [tab, setTab] = useState('overview');
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [alert, setAlert] = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(null); // user object

  const fetchAll = useCallback(async () => {
    setLoading(true);
    try {
      const [statsRes, usersRes, tasksRes] = await Promise.all([
        api.get('/admin/stats'),
        api.get('/admin/users?limit=50'),
        api.get('/admin/tasks?limit=50'),
      ]);
      setStats(statsRes.data.data);
      setUsers(usersRes.data.data);
      setTasks(tasksRes.data.data);
    } catch (err) {
      setAlert({
        type: 'error',
        message: err.response?.data?.error || 'Failed to load admin data',
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAll();
  }, [fetchAll]);

  const handleRoleChange = async (userId, newRole) => {
    // Optimistic update — flip locally first, revert on error
    const previous = users;
    setUsers(users.map((u) => (u._id === userId ? { ...u, role: newRole } : u)));

    try {
      await api.put(`/admin/users/${userId}/role`, { role: newRole });
      setAlert({ type: 'success', message: 'Role updated' });
      // Refresh stats to reflect admin count change
      const statsRes = await api.get('/admin/stats');
      setStats(statsRes.data.data);
    } catch (err) {
      setUsers(previous); // Revert
      setAlert({
        type: 'error',
        message: err.response?.data?.error || 'Failed to update role',
      });
    }
  };

  const handleDelete = async () => {
    if (!confirmDelete) return;
    try {
      await api.delete(`/admin/users/${confirmDelete._id}`);
      setUsers(users.filter((u) => u._id !== confirmDelete._id));
      setAlert({ type: 'success', message: `Deleted ${confirmDelete.email}` });
      setConfirmDelete(null);
      // Re-fetch stats and tasks since cascade-delete removed tasks
      const [statsRes, tasksRes] = await Promise.all([
        api.get('/admin/stats'),
        api.get('/admin/tasks?limit=50'),
      ]);
      setStats(statsRes.data.data);
      setTasks(tasksRes.data.data);
    } catch (err) {
      setAlert({
        type: 'error',
        message: err.response?.data?.error || 'Failed to delete user',
      });
      setConfirmDelete(null);
    }
  };

  if (loading) return <Spinner />;

  return (
    <div className="admin-page">
      <h1 className="page-title">Admin Panel</h1>

      {alert && (
        <Alert
          type={alert.type}
          message={alert.message}
          autoClose={3000}
          onClose={() => setAlert(null)}
        />
      )}

      <div className="admin-tabs">
        {['overview', 'users', 'tasks'].map((t) => (
          <button
            key={t}
            type="button"
            className={`admin-tab ${tab === t ? 'admin-tab--active' : ''}`}
            onClick={() => setTab(t)}
          >
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {tab === 'overview' && stats && (
        <div className="admin-overview">
          <div className="admin-stats-grid">
            <div className="stat-card">
              <div className="stat-card__label">Total Users</div>
              <div className="stat-card__value">{stats.users.total}</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__label">Admins</div>
              <div className="stat-card__value">{stats.users.admins}</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__label">Regular Users</div>
              <div className="stat-card__value">{stats.users.regular}</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__label">Total Tasks</div>
              <div className="stat-card__value">{stats.tasks.total}</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__label">To Do</div>
              <div className="stat-card__value">{stats.tasks.todo}</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__label">In Progress</div>
              <div className="stat-card__value">{stats.tasks['in-progress']}</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__label">Done</div>
              <div className="stat-card__value">{stats.tasks.done}</div>
            </div>
          </div>
        </div>
      )}

      {tab === 'users' && (
        <div className="admin-users">
          <table className="admin-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Joined</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => {
                const isSelf = u._id === currentUser?._id;
                return (
                  <tr key={u._id}>
                    <td>
                      {u.name}
                      {isSelf && <span className="badge badge--info"> you</span>}
                    </td>
                    <td>{u.email}</td>
                    <td>
                      <select
                        value={u.role}
                        disabled={isSelf}
                        onChange={(e) => handleRoleChange(u._id, e.target.value)}
                        className="form-select form-select--small"
                      >
                        <option value="user">user</option>
                        <option value="admin">admin</option>
                      </select>
                    </td>
                    <td>{new Date(u.createdAt).toLocaleDateString()}</td>
                    <td>
                      <button
                        type="button"
                        className="btn btn--danger btn--small"
                        disabled={isSelf}
                        onClick={() => setConfirmDelete(u)}
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'tasks' && (
        <div className="admin-tasks">
          <table className="admin-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Owner</th>
                <th>Status</th>
                <th>Priority</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map((t) => (
                <tr key={t._id}>
                  <td>{t.title}</td>
                  <td>{t.user?.name || '—'}</td>
                  <td>
                    <span className={`badge badge--${t.status}`}>{t.status}</span>
                  </td>
                  <td>
                    <span className={`badge badge--priority-${t.priority}`}>
                      {t.priority}
                    </span>
                  </td>
                  <td>{new Date(t.createdAt).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal
        isOpen={!!confirmDelete}
        onClose={() => setConfirmDelete(null)}
        title="Delete User"
        size="small"
      >
        <p>
          Permanently delete <strong>{confirmDelete?.email}</strong> and all
          their tasks? This cannot be undone.
        </p>
        <div className="modal-actions">
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => setConfirmDelete(null)}
          >
            Cancel
          </button>
          <button
            type="button"
            className="btn btn--danger"
            onClick={handleDelete}
          >
            Delete
          </button>
        </div>
      </Modal>
    </div>
  );
}

export default AdminPage;
