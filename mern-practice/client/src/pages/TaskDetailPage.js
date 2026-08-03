import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useTask } from '../context/TaskContext';
import TaskForm from '../components/tasks/TaskForm';
import Modal from '../components/common/Modal';
import Alert from '../components/common/Alert';
import Spinner from '../components/common/Spinner';

/**
 * TaskDetailPage — Full detail view for a single task.
 *
 * LEARNING NOTE: useParams hook.
 * React Router v6 provides useParams() to access URL parameters.
 * For a route like /tasks/:id, useParams() returns { id: "abc123" }.
 *
 * This is how you build detail/edit pages — the ID comes from the URL,
 * not from props. This makes the page bookmarkable and shareable.
 */
function TaskDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { task, getTask, updateTask, deleteTask, clearTask, loading } =
    useTask();

  const [isEditing, setIsEditing] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [alert, setAlert] = useState(null);

  /**
   * LEARNING NOTE: Fetch task data when the component mounts or ID changes.
   * Also clean up (clearTask) when unmounting to avoid showing stale data
   * when navigating to a different task.
   */
  useEffect(() => {
    getTask(id);

    // Cleanup: clear single task data when leaving this page
    return () => {
      clearTask();
    };
  }, [id, getTask, clearTask]);

  const handleUpdate = useCallback(
    async (taskData) => {
      try {
        await updateTask(id, taskData);
        setIsEditing(false);
        setAlert({ type: 'success', message: 'Task updated successfully!' });
        // Re-fetch to get the latest data
        getTask(id);
      } catch (err) {
        setAlert({
          type: 'error',
          message: err.response?.data?.message || 'Failed to update task',
        });
      }
    },
    [id, updateTask, getTask]
  );

  const handleDelete = useCallback(async () => {
    try {
      await deleteTask(id);
      navigate('/tasks', { replace: true });
    } catch (err) {
      setAlert({
        type: 'error',
        message: err.response?.data?.message || 'Failed to delete task',
      });
      setShowDeleteModal(false);
    }
  }, [id, deleteTask, navigate]);

  // Format date for display
  const formatDate = (dateStr) => {
    if (!dateStr) return 'Not set';
    return new Date(dateStr).toLocaleDateString('en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  if (loading && !task) {
    return (
      <div className="page-loading">
        <Spinner size="large" />
      </div>
    );
  }

  if (!task) {
    return (
      <div className="empty-state">
        <p className="empty-state__text">Task not found.</p>
        <button className="btn btn--primary" onClick={() => navigate('/tasks')}>
          Back to Tasks
        </button>
      </div>
    );
  }

  const isOverdue =
    task.dueDate &&
    new Date(task.dueDate) < new Date() &&
    task.status !== 'done';

  return (
    <div className="task-detail">
      {/* Back Button */}
      <button
        className="btn btn--ghost task-detail__back"
        onClick={() => navigate('/tasks')}
      >
        &larr; Back to Tasks
      </button>

      {/* Alerts */}
      {alert && (
        <Alert
          type={alert.type}
          message={alert.message}
          autoClose={3000}
          onClose={() => setAlert(null)}
        />
      )}

      {isEditing ? (
        /* ---------- EDIT MODE ---------- */
        <div className="task-detail__edit">
          <div className="task-detail__edit-header">
            <h1 className="page-title">Edit Task</h1>
            <button
              className="btn btn--ghost"
              onClick={() => setIsEditing(false)}
            >
              Cancel
            </button>
          </div>
          <TaskForm
            initialData={task}
            onSubmit={handleUpdate}
            loading={loading}
          />
        </div>
      ) : (
        /* ---------- VIEW MODE ---------- */
        <div className="task-detail__view">
          {/* Header with title and actions */}
          <div className="task-detail__header">
            <div>
              <h1 className="task-detail__title">{task.title}</h1>
              <div className="task-detail__badges">
                <span className={`badge badge--${task.status || 'todo'}`}>
                  {task.status || 'todo'}
                </span>
                <span
                  className={`badge badge--priority-${task.priority || 'medium'}`}
                >
                  {task.priority || 'medium'} priority
                </span>
                {isOverdue && (
                  <span className="badge badge--overdue">Overdue</span>
                )}
              </div>
            </div>
            <div className="task-detail__actions">
              <button
                className="btn btn--primary"
                onClick={() => setIsEditing(true)}
              >
                Edit
              </button>
              <button
                className="btn btn--danger"
                onClick={() => setShowDeleteModal(true)}
              >
                Delete
              </button>
            </div>
          </div>

          {/* Description */}
          <div className="task-detail__section">
            <h2 className="task-detail__section-title">Description</h2>
            <p className="task-detail__description">
              {task.description || 'No description provided.'}
            </p>
          </div>

          {/* Details Grid */}
          <div className="task-detail__section">
            <h2 className="task-detail__section-title">Details</h2>
            <div className="task-detail__grid">
              <div className="task-detail__field">
                <span className="task-detail__label">Status</span>
                <span className={`badge badge--${task.status}`}>
                  {task.status}
                </span>
              </div>
              <div className="task-detail__field">
                <span className="task-detail__label">Priority</span>
                <span className={`badge badge--priority-${task.priority}`}>
                  {task.priority}
                </span>
              </div>
              <div className="task-detail__field">
                <span className="task-detail__label">Due Date</span>
                <span
                  className={isOverdue ? 'text--danger' : ''}
                >
                  {formatDate(task.dueDate)}
                </span>
              </div>
              <div className="task-detail__field">
                <span className="task-detail__label">Created</span>
                <span>{formatDate(task.createdAt)}</span>
              </div>
            </div>
          </div>

          {/* Tags */}
          {task.tags && task.tags.length > 0 && (
            <div className="task-detail__section">
              <h2 className="task-detail__section-title">Tags</h2>
              <div className="task-detail__tags">
                {task.tags.map((tag, index) => (
                  <span key={index} className="chip">
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={showDeleteModal}
        onClose={() => setShowDeleteModal(false)}
        title="Confirm Delete"
        size="small"
      >
        <div className="confirm-dialog">
          <p>
            Are you sure you want to delete <strong>"{task.title}"</strong>?
          </p>
          <p className="confirm-dialog__warning">
            This action cannot be undone.
          </p>
          <div className="confirm-dialog__actions">
            <button
              className="btn btn--ghost"
              onClick={() => setShowDeleteModal(false)}
            >
              Cancel
            </button>
            <button className="btn btn--danger" onClick={handleDelete}>
              Delete Task
            </button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

export default TaskDetailPage;
