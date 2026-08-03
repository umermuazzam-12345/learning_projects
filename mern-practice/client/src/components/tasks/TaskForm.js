import React, { useState, useEffect } from 'react';

/**
 * TaskForm — Reusable form for creating and editing tasks.
 *
 * LEARNING NOTE: Controlled Components Pattern.
 * Every form input's value is controlled by React state. This means:
 * - React is the "single source of truth" for form data
 * - We can validate, transform, or block input changes
 * - The form is always in sync with our state
 *
 * ALTERNATIVE: Uncontrolled components use refs (useRef) to read
 * DOM values directly. Simpler for basic forms, but harder to validate
 * or manipulate. Most React apps use controlled components.
 *
 * LEARNING NOTE: Client-side validation.
 * We validate before submitting to give instant feedback. But ALWAYS
 * validate on the server too — client validation can be bypassed.
 *
 * @param {Object} initialData - Pre-fill form for editing (null for create)
 * @param {function} onSubmit - Called with form data when valid
 * @param {boolean} loading - Disable form while submitting
 */
function TaskForm({ initialData = null, onSubmit, loading = false }) {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    status: 'todo',
    priority: 'medium',
    dueDate: '',
    tags: '',
  });

  const [errors, setErrors] = useState({});

  /**
   * LEARNING NOTE: Pre-fill form when editing.
   * useEffect watches initialData — when it changes (e.g., task loaded
   * from API), we populate the form fields.
   */
  useEffect(() => {
    if (initialData) {
      setFormData({
        title: initialData.title || '',
        description: initialData.description || '',
        status: initialData.status || 'todo',
        priority: initialData.priority || 'medium',
        dueDate: initialData.dueDate
          ? new Date(initialData.dueDate).toISOString().split('T')[0]
          : '',
        tags: initialData.tags ? initialData.tags.join(', ') : '',
      });
    }
  }, [initialData]);

  /**
   * LEARNING NOTE: Computed name pattern.
   * [e.target.name] uses the input's name attribute as the key.
   * This lets one handler manage ALL form fields instead of writing
   * a separate handler for each field. DRY (Don't Repeat Yourself).
   */
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));

    // Clear error for this field when user starts typing
    if (errors[name]) {
      setErrors((prev) => ({
        ...prev,
        [name]: '',
      }));
    }
  };

  // ---------- Validation ----------
  const validate = () => {
    const newErrors = {};

    if (!formData.title.trim()) {
      newErrors.title = 'Title is required';
    } else if (formData.title.trim().length < 3) {
      newErrors.title = 'Title must be at least 3 characters';
    } else if (formData.title.trim().length > 100) {
      newErrors.title = 'Title must be less than 100 characters';
    }

    if (formData.description.length > 500) {
      newErrors.description = 'Description must be less than 500 characters';
    }

    if (formData.dueDate) {
      const dueDate = new Date(formData.dueDate);
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      // Only warn for new tasks (not editing existing ones)
      if (!initialData && dueDate < today) {
        newErrors.dueDate = 'Due date cannot be in the past';
      }
    }

    setErrors(newErrors);
    // Return true if no errors
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    // LEARNING NOTE: preventDefault stops the browser's default form
    // submission behavior (which would cause a full page reload).
    e.preventDefault();

    if (!validate()) return;

    // Transform tags string into array
    const taskData = {
      ...formData,
      tags: formData.tags
        ? formData.tags
            .split(',')
            .map((tag) => tag.trim())
            .filter((tag) => tag !== '')
        : [],
    };

    onSubmit(taskData);
  };

  // Helper to remove a tag chip
  const removeTag = (tagToRemove) => {
    const tags = formData.tags
      .split(',')
      .map((t) => t.trim())
      .filter((t) => t !== tagToRemove)
      .join(', ');
    setFormData((prev) => ({ ...prev, tags }));
  };

  // Parse tags for chip display
  const tagList = formData.tags
    ? formData.tags
        .split(',')
        .map((t) => t.trim())
        .filter((t) => t !== '')
    : [];

  return (
    <form className="task-form" onSubmit={handleSubmit} noValidate>
      {/* Title Field */}
      <div className={`form-group ${errors.title ? 'form-group--error' : ''}`}>
        <label htmlFor="title" className="form-label">
          Title <span className="form-required">*</span>
        </label>
        <input
          type="text"
          id="title"
          name="title"
          className="form-input"
          value={formData.title}
          onChange={handleChange}
          placeholder="Enter task title"
          disabled={loading}
        />
        {errors.title && <span className="form-error">{errors.title}</span>}
      </div>

      {/* Description Field */}
      <div className={`form-group ${errors.description ? 'form-group--error' : ''}`}>
        <label htmlFor="description" className="form-label">
          Description
        </label>
        <textarea
          id="description"
          name="description"
          className="form-input form-textarea"
          value={formData.description}
          onChange={handleChange}
          placeholder="Describe the task..."
          rows={4}
          disabled={loading}
        />
        <span className="form-hint">
          {formData.description.length}/500 characters
        </span>
        {errors.description && (
          <span className="form-error">{errors.description}</span>
        )}
      </div>

      {/* Status and Priority — Side by side */}
      <div className="form-row">
        <div className="form-group">
          <label htmlFor="status" className="form-label">
            Status
          </label>
          <select
            id="status"
            name="status"
            className="form-input form-select"
            value={formData.status}
            onChange={handleChange}
            disabled={loading}
          >
            <option value="todo">To Do</option>
            <option value="in-progress">In Progress</option>
            <option value="done">Done</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="priority" className="form-label">
            Priority
          </label>
          <select
            id="priority"
            name="priority"
            className="form-input form-select"
            value={formData.priority}
            onChange={handleChange}
            disabled={loading}
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
        </div>
      </div>

      {/* Due Date */}
      <div className={`form-group ${errors.dueDate ? 'form-group--error' : ''}`}>
        <label htmlFor="dueDate" className="form-label">
          Due Date
        </label>
        <input
          type="date"
          id="dueDate"
          name="dueDate"
          className="form-input"
          value={formData.dueDate}
          onChange={handleChange}
          disabled={loading}
        />
        {errors.dueDate && (
          <span className="form-error">{errors.dueDate}</span>
        )}
      </div>

      {/* Tags */}
      <div className="form-group">
        <label htmlFor="tags" className="form-label">
          Tags
        </label>
        <input
          type="text"
          id="tags"
          name="tags"
          className="form-input"
          value={formData.tags}
          onChange={handleChange}
          placeholder="Enter tags separated by commas"
          disabled={loading}
        />
        <span className="form-hint">Separate tags with commas</span>

        {/* Tag Chips Preview */}
        {tagList.length > 0 && (
          <div className="task-form__tags">
            {tagList.map((tag, index) => (
              <span key={index} className="chip chip--removable">
                {tag}
                <button
                  type="button"
                  className="chip__remove"
                  onClick={() => removeTag(tag)}
                  aria-label={`Remove tag ${tag}`}
                >
                  &times;
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Submit Button */}
      <div className="form-actions">
        <button
          type="submit"
          className="btn btn--primary"
          disabled={loading}
        >
          {loading ? 'Saving...' : initialData ? 'Update Task' : 'Create Task'}
        </button>
      </div>
    </form>
  );
}

export default TaskForm;
