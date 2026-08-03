import React, { useState, useEffect } from 'react';
import { useTask } from '../../context/TaskContext';
import useDebounce from '../../hooks/useDebounce';

/**
 * TaskFilters — Filter bar for the task list.
 *
 * LEARNING NOTE: Lifting State Up vs Context.
 * We COULD keep filter state local to TaskListPage and pass it down.
 * Instead, we store it in TaskContext so:
 * 1. Filters persist when navigating away and back
 * 2. Multiple components can read/modify filters
 * 3. The Navbar search can also update the same filters
 *
 * This is a trade-off. Local state is simpler; context is more powerful.
 * Use context when multiple unrelated components need access.
 */
function TaskFilters() {
  const { filters, setFilters, getTasks } = useTask();
  const [localSearch, setLocalSearch] = useState(filters.search || '');

  // Debounce the search input
  const debouncedSearch = useDebounce(localSearch, 500);

  // When debounced search changes, update context filters
  useEffect(() => {
    if (debouncedSearch !== filters.search) {
      setFilters({ search: debouncedSearch });
    }
  }, [debouncedSearch, filters.search, setFilters]);

  // Keep the input in sync when the search filter is changed from
  // OUTSIDE this component (e.g. the global navbar search). Setting
  // the same value is a no-op in React, so this won't loop with the
  // debounce effect above.
  useEffect(() => {
    setLocalSearch(filters.search || '');
  }, [filters.search]);

  /**
   * LEARNING NOTE: When filters change, re-fetch tasks.
   * We watch the CONTEXT filters (not local state) to avoid
   * unnecessary fetches during typing.
   */
  useEffect(() => {
    getTasks({
      search: filters.search,
      status: filters.status,
      priority: filters.priority,
      sortBy: filters.sortBy,
      sortOrder: filters.sortOrder,
      page: 1, // Reset to page 1 when filters change
    });
  }, [filters, getTasks]);

  const handleFilterChange = (key, value) => {
    setFilters({ [key]: value });
  };

  const clearFilters = () => {
    setLocalSearch('');
    setFilters({
      search: '',
      status: '',
      priority: '',
      sortBy: 'createdAt',
      sortOrder: 'desc',
    });
  };

  // Check if any filters are active
  const hasActiveFilters =
    filters.search || filters.status || filters.priority;

  return (
    <div className="task-filters">
      {/* Search */}
      <div className="task-filters__group">
        <input
          type="text"
          className="form-input task-filters__search"
          placeholder="Search tasks..."
          value={localSearch}
          onChange={(e) => setLocalSearch(e.target.value)}
          aria-label="Search tasks"
        />
      </div>

      {/* Status Filter */}
      <div className="task-filters__group">
        <label className="task-filters__label">Status</label>
        <div className="task-filters__buttons">
          {['', 'todo', 'in-progress', 'done'].map((status) => (
            <button
              key={status}
              className={`btn btn--filter ${
                filters.status === status ? 'btn--filter-active' : ''
              }`}
              onClick={() => handleFilterChange('status', status)}
            >
              {status === '' ? 'All' : status}
            </button>
          ))}
        </div>
      </div>

      {/* Priority Filter */}
      <div className="task-filters__group">
        <label className="task-filters__label">Priority</label>
        <select
          className="form-input form-select task-filters__select"
          value={filters.priority}
          onChange={(e) => handleFilterChange('priority', e.target.value)}
        >
          <option value="">All Priorities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
      </div>

      {/* Sort */}
      <div className="task-filters__group">
        <label className="task-filters__label">Sort By</label>
        <select
          className="form-input form-select task-filters__select"
          value={`${filters.sortBy}-${filters.sortOrder}`}
          onChange={(e) => {
            const [sortBy, sortOrder] = e.target.value.split('-');
            setFilters({ sortBy, sortOrder });
          }}
        >
          <option value="createdAt-desc">Newest First</option>
          <option value="createdAt-asc">Oldest First</option>
          <option value="dueDate-asc">Due Date (Earliest)</option>
          <option value="dueDate-desc">Due Date (Latest)</option>
          <option value="priority-desc">Priority (High to Low)</option>
          <option value="priority-asc">Priority (Low to High)</option>
          <option value="title-asc">Title (A-Z)</option>
          <option value="title-desc">Title (Z-A)</option>
        </select>
      </div>

      {/* Clear Filters */}
      {hasActiveFilters && (
        <button
          className="btn btn--ghost task-filters__clear"
          onClick={clearFilters}
        >
          Clear Filters
        </button>
      )}
    </div>
  );
}

export default TaskFilters;
