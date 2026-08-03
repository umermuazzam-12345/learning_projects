import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTask } from '../context/TaskContext';
import { useAuth } from '../context/AuthContext';
import TaskStats from '../components/tasks/TaskStats';
import TaskCard from '../components/tasks/TaskCard';
import TaskForm from '../components/tasks/TaskForm';
import Alert from '../components/common/Alert';
import Spinner from '../components/common/Spinner';

/**
 * DashboardPage — Overview page showing stats, recent tasks, and quick-add.
 *
 * LEARNING NOTE: This page composes multiple components together.
 * Each component is self-contained with its own logic, but the page
 * orchestrates them and handles cross-component concerns (like
 * refreshing the task list after creating a new task).
 *
 * COMPOSITION PATTERN:
 * Dashboard doesn't re-implement TaskStats or TaskCard logic.
 * It just arranges them on the page. This is React's composition model —
 * small, focused components assembled into larger ones.
 */
function DashboardPage() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const { tasks, getTasks, createTask, loading } = useTask();
  const [showQuickAdd, setShowQuickAdd] = useState(false);
  const [alert, setAlert] = useState(null);

  // Fetch recent tasks on mount
  useEffect(() => {
    getTasks({ limit: 5, sortBy: 'createdAt', sortOrder: 'desc' });
  }, [getTasks]);

  /**
   * LEARNING NOTE: useCallback memoizes this function so it doesn't
   * change reference between renders. This prevents unnecessary
   * re-renders of TaskForm which receives this as a prop.
   */
  const handleQuickAdd = useCallback(
    async (taskData) => {
      try {
        await createTask(taskData);
        setShowQuickAdd(false);
        setAlert({ type: 'success', message: 'Task created successfully!' });
        // Refresh the recent tasks list
        getTasks({ limit: 5, sortBy: 'createdAt', sortOrder: 'desc' });
      } catch (err) {
        setAlert({
          type: 'error',
          message: err.response?.data?.message || 'Failed to create task',
        });
      }
    },
    [createTask, getTasks]
  );

  // Get greeting based on time of day
  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 18) return 'Good afternoon';
    return 'Good evening';
  };

  return (
    <div className="dashboard">
      {/* Welcome Header */}
      <div className="dashboard__header">
        <div>
          <h1 className="dashboard__greeting">
            {getGreeting()}, {user?.name || 'there'}!
          </h1>
          <p className="dashboard__subtitle">
            Here's an overview of your tasks.
          </p>
        </div>
        <button
          className="btn btn--primary"
          onClick={() => setShowQuickAdd(!showQuickAdd)}
        >
          {showQuickAdd ? 'Cancel' : '+ New Task'}
        </button>
      </div>

      {/* Alerts */}
      {alert && (
        <Alert
          type={alert.type}
          message={alert.message}
          autoClose={3000}
          onClose={() => setAlert(null)}
        />
      )}

      {/* Quick Add Form */}
      {showQuickAdd && (
        <div className="dashboard__quick-add">
          <h2 className="section-title">Quick Add Task</h2>
          <TaskForm onSubmit={handleQuickAdd} loading={loading} />
        </div>
      )}

      {/* Stats Section */}
      <section className="dashboard__section">
        <h2 className="section-title">Overview</h2>
        <TaskStats />
      </section>

      {/* Recent Tasks Section */}
      <section className="dashboard__section">
        <div className="dashboard__section-header">
          <h2 className="section-title">Recent Tasks</h2>
          <button
            className="btn btn--ghost"
            onClick={() => navigate('/tasks')}
          >
            View All Tasks &rarr;
          </button>
        </div>

        {loading ? (
          <Spinner />
        ) : tasks.length === 0 ? (
          <div className="empty-state">
            <p className="empty-state__text">No tasks yet.</p>
            <p className="empty-state__subtext">
              Create your first task to get started!
            </p>
            <button
              className="btn btn--primary"
              onClick={() => setShowQuickAdd(true)}
            >
              + Create Task
            </button>
          </div>
        ) : (
          <div className="task-grid">
            {tasks.slice(0, 5).map((task) => (
              <TaskCard key={task._id} task={task} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default DashboardPage;
