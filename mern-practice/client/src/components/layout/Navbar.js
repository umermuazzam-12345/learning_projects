import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import useDebounce from '../../hooks/useDebounce';

/**
 * Navbar — Top navigation bar.
 *
 * LEARNING NOTE: This component demonstrates several patterns:
 * 1. Consuming context via custom hook (useAuth)
 * 2. Debounced search input
 * 3. Click-outside-to-close dropdown pattern
 * 4. useRef for DOM element references
 *
 * @param {function} onSearch - Called with debounced search value
 * @param {function} onToggleSidebar - Toggles mobile sidebar
 */
function Navbar({ onSearch, onToggleSidebar }) {
  const { user, logout } = useAuth();
  const [searchTerm, setSearchTerm] = useState('');
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const dropdownRef = useRef(null);

  // Debounce search input to avoid excessive API calls
  const debouncedSearch = useDebounce(searchTerm, 500);

  // Fire onSearch when debounced value changes
  useEffect(() => {
    if (onSearch) {
      onSearch(debouncedSearch);
    }
  }, [debouncedSearch, onSearch]);

  /**
   * LEARNING NOTE: Click-outside pattern using useRef + useEffect.
   * We attach a click listener to the document and check if the
   * click target is outside our dropdown ref.
   *
   * useRef gives us a reference to the actual DOM element. Unlike state,
   * changing ref.current does NOT trigger a re-render. It's perfect for
   * storing mutable values that don't affect rendering (DOM nodes, timers, etc.).
   */
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setDropdownOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Get user initials for avatar
  const getInitials = (name) => {
    if (!name) return '?';
    return name
      .split(' ')
      .map((n) => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <nav className="navbar">
      {/* Mobile hamburger menu */}
      <button
        className="navbar__hamburger"
        onClick={onToggleSidebar}
        aria-label="Toggle sidebar"
      >
        <span className="navbar__hamburger-line" />
        <span className="navbar__hamburger-line" />
        <span className="navbar__hamburger-line" />
      </button>

      {/* App Title */}
      <div className="navbar__brand">
        <h1 className="navbar__title">Task Manager</h1>
      </div>

      {/* Search Input */}
      <div className="navbar__search">
        <input
          type="text"
          className="navbar__search-input"
          placeholder="Search tasks..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          aria-label="Search tasks"
        />
        <span className="navbar__search-icon">&#128269;</span>
      </div>

      {/* User Dropdown */}
      <div className="navbar__user" ref={dropdownRef}>
        <button
          className="navbar__user-btn"
          onClick={() => setDropdownOpen(!dropdownOpen)}
          aria-expanded={dropdownOpen}
          aria-haspopup="true"
        >
          <div className="navbar__avatar">{getInitials(user?.name)}</div>
          <span className="navbar__username">{user?.name || 'User'}</span>
        </button>

        {/* LEARNING NOTE: Conditional rendering with && short-circuit.
            If dropdownOpen is false, React renders nothing. */}
        {dropdownOpen && (
          <div className="navbar__dropdown">
            <div className="navbar__dropdown-header">
              <strong>{user?.name}</strong>
              <small>{user?.email}</small>
            </div>
            <hr className="navbar__dropdown-divider" />
            <button
              className="navbar__dropdown-item"
              onClick={() => {
                setDropdownOpen(false);
                window.location.href = '/profile';
              }}
            >
              Profile
            </button>
            <button
              className="navbar__dropdown-item navbar__dropdown-item--danger"
              onClick={() => {
                setDropdownOpen(false);
                logout();
              }}
            >
              Logout
            </button>
          </div>
        )}
      </div>
    </nav>
  );
}

export default Navbar;
