import React, { useState, useCallback } from 'react';
import { useTask } from '../context/TaskContext';
import TaskFilters from '../components/tasks/TaskFilters';
import TaskCard from '../components/tasks/TaskCard';
import Pagination from '../components/common/Pagination';
import Modal from '../components/common/Modal';
import TaskForm from '../components/tasks/TaskForm';
import Alert from '../components/common/Alert';
import Spinner from '../components/common/Spinner';

/**
 * TaskListPage — Full task list with filters, pagination, and create modal.
 *
 * LEARNING NOTE: State location decisions.
 * - Task data, filters, pagination → TaskContext (shared state)
 * - Modal open/close, local alerts → Component state (UI-only state)
 *
 * RULE OF THUMB: If only this component cares about it, use local state.
 * If multiple components need it, lift to context or parent.
 */
function TaskListPage() {
  const {
    tasks,
    pagination,
    loading,
    error,
    filters,
    getTasks,
    createTask,
  } = useTask();

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [alert, setAlert] = useState(null);
  const [viewMode, setViewMode] = useState('grid'); // 'grid' or 'list'

  const handleCreateTask = useCallback(
    async (taskData) => {
      try {
        await createTask(taskData);
        setShowCreateModal(false);
        setAlert({ type: 'success', message: 'Task created successfully!' });
        // Refresh tasks list with current filters
        getTasks({
          ...filters,
          page: 1,
        });
      } catch (err) {
        setAlert({
          type: 'error',
          message: err.response?.data?.message || 'Failed to create task',
        });
      }
    },
    [createTask, filters, getTasks]
  );

  const handlePageChange = useCallback(
    (page) => {
      getTasks({
        ...filters,
        page,
      });
      // Scroll to top
      window.scrollTo({ top: 0, behavior: 'smooth' });
    },
    [filters, getTasks]
  );

  return (
    <div className="task-list-page">
      {/* Page Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Tasks</h1>
          <p className="page-subtitle">
            {pagination.total} task{pagination.total !== 1 ? 's' : ''} total
          </p>
        </div>
        <div className="page-header__actions">
          {/* View Mode Toggle */}
          <div className="view-toggle">
            <button
              className={`btn btn--ghost btn--small ${viewMode === 'grid' ? 'btn--active' : ''}`}
              onClick={() => setViewMode('grid')}
              title="Grid view"
            >
              &#9638;&#9638;
            </button>
            <button
              className={`btn btn--ghost btn--small ${viewMode === 'list' ? 'btn--active' : ''}`}
              onClick={() => setViewMode('list')}
              title="List view"
            >
              &#9776;
            </button>
          </div>

          {/* Create Button (FAB-style on mobile) */}
          <button
            className="btn btn--primary task-list-page__create-btn"
            onClick={() => setShowCreateModal(true)}
          >
            + New Task
          </button>
        </div>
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

      {/* Error State */}
      {error && (
        <Alert type="error" message={error} dismissible={false} />
      )}

      {/* Filters */}
      <TaskFilters />

      {/* Task List */}
      {loading ? (
        <Spinner />
      ) : tasks.length === 0 ? (
        <div className="empty-state">
          <p className="empty-state__text">No tasks found.</p>
          <p className="empty-state__subtext">
            {filters.search || filters.status || filters.priority
              ? 'Try adjusting your filters.'
              : 'Create your first task to get started!'}
          </p>
          {!filters.search && !filters.status && !filters.priority && (
            <button
              className="btn btn--primary"
              onClick={() => setShowCreateModal(true)}
            >
              + Create Task
            </button>
          )}
        </div>
      ) : (
        <>
          <div className={`task-${viewMode}`}>
            {tasks.map((task) => (
              <TaskCard key={task._id} task={task} />
            ))}
          </div>

          {/* Pagination */}
          <Pagination
            currentPage={pagination.page}
            totalPages={pagination.totalPages}
            onPageChange={handlePageChange}
          />
        </>
      )}

      {/* Create Task Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Create New Task"
        size="large"
      >
        <TaskForm onSubmit={handleCreateTask} loading={loading} />
      </Modal>
    </div>
  );
}

export default TaskListPage;
