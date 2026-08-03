import React, { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTask } from '../../context/TaskContext';

/**
 * TaskCard — Displays a task summary in a card format.
 *
 * LEARNING NOTE: This component demonstrates:
 * 1. useNavigate hook for programmatic navigation
 * 2. Confirmation before destructive actions (delete)
 * 3. Quick actions that update state without navigating away
 * 4. Date formatting
 * 5. Dynamic CSS classes based on data (status, priority)
 *
 * @param {Object} task - The task object to display
 */
function TaskCard({ task }) {
  const navigate = useNavigate();
  const { updateTask, deleteTask } = useTask();
  const [showConfirm, setShowConfirm] = useState(false);

  /**
   * LEARNING NOTE: useCallback is important here because this component
   * might be rendered many times in a list. Without memoization, each
   * card creates new function references on every parent re-render.
   */
  const handleStatusChange = useCallback(
    async (e, newStatus) => {
      // Stop the click from navigating to detail page
      e.stopPropagation();
      try {
        await updateTask(task._id, { status: newStatus });
      } catch (err) {
        console.error('Failed to update status:', err);
      }
    },
    [task._id, updateTask]
  );

  const handleDelete = useCallback(
    async (e) => {
      e.stopPropagation();
      try {
        await deleteTask(task._id);
      } catch (err) {
        console.error('Failed to delete task:', err);
      }
      setShowConfirm(false);
    },
    [task._id, deleteTask]
  );

  const handleCardClick = () => {
    navigate(`/tasks/${task._id}`);
  };

  // Format due date for display
  const formatDate = (dateStr) => {
    if (!dateStr) return null;
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  // Check if task is overdue
  const isOverdue =
    task.dueDate &&
    new Date(task.dueDate) < new Date() &&
    task.status !== 'done';

  // Status cycle: todo → in-progress → done → todo
  const nextStatus = {
    todo: 'in-progress',
    'in-progress': 'done',
    done: 'todo',
  };

  return (
    <div
      className={`task-card ${isOverdue ? 'task-card--overdue' : ''}`}
      onClick={handleCardClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === 'Enter' && handleCardClick()}
    >
      {/* Priority indicator strip */}
      <div className={`task-card__priority-strip task-card__priority-strip--${task.priority || 'medium'}`} />

      <div className="task-card__content">
        <div className="task-card__header">
          <h3 className="task-card__title">{task.title}</h3>
          <span className={`badge badge--${task.status || 'todo'}`}>
            {task.status || 'todo'}
          </span>
        </div>

        {task.description && (
          <p className="task-card__description">
            {task.description.length > 100
              ? `${task.description.substring(0, 100)}...`
              : task.description}
          </p>
        )}

        {/* Tags */}
        {task.tags && task.tags.length > 0 && (
          <div className="task-card__tags">
            {task.tags.map((tag, index) => (
              <span key={index} className="chip">
                {tag}
              </span>
            ))}
          </div>
        )}

        <div className="task-card__footer">
          <div className="task-card__meta">
            {task.dueDate && (
              <span
                className={`task-card__date ${
                  isOverdue ? 'task-card__date--overdue' : ''
                }`}
              >
                {isOverdue ? 'Overdue: ' : 'Due: '}
                {formatDate(task.dueDate)}
              </span>
            )}
            <span className={`task-card__priority badge badge--priority-${task.priority || 'medium'}`}>
              {task.priority || 'medium'}
            </span>
          </div>

          {/* Quick actions */}
          <div className="task-card__actions">
            <button
              className="btn btn--ghost btn--small"
              onClick={(e) =>
                handleStatusChange(e, nextStatus[task.status] || 'in-progress')
              }
              title={`Move to ${nextStatus[task.status] || 'in-progress'}`}
            >
              {task.status === 'done' ? '\u21BA' : '\u2192'}
            </button>

            {!showConfirm ? (
              <button
                className="btn btn--ghost btn--small btn--danger-text"
                onClick={(e) => {
                  e.stopPropagation();
                  setShowConfirm(true);
                }}
                title="Delete task"
              >
                &#128465;
              </button>
            ) : (
              <div className="task-card__confirm" onClick={(e) => e.stopPropagation()}>
                <span>Delete?</span>
                <button
                  className="btn btn--danger btn--small"
                  onClick={handleDelete}
                >
                  Yes
                </button>
                <button
                  className="btn btn--ghost btn--small"
                  onClick={(e) => {
                    e.stopPropagation();
                    setShowConfirm(false);
                  }}
                >
                  No
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default TaskCard;
