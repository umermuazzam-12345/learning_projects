import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

/**
 * Sidebar — Navigation sidebar with links.
 *
 * LEARNING NOTE: NavLink vs Link:
 * - <Link> renders an anchor tag with client-side navigation (no page reload)
 * - <NavLink> does the same, but ALSO provides an "active" state.
 *   When the current URL matches the link's "to" prop, NavLink adds
 *   an "active" className (or accepts a function for custom styling).
 *   This is perfect for navigation menus where you want to highlight
 *   the current page.
 *
 * @param {boolean} isOpen - Controls mobile sidebar visibility
 * @param {function} onClose - Called to close sidebar (mobile)
 */
function Sidebar({ isOpen, onClose }) {
  const { user } = useAuth();

  // Navigation items — easy to add new ones.
  // Admin link is conditionally added so non-admins never see it.
  const navItems = [
    { to: '/dashboard', icon: '⌂', label: 'Dashboard' },
    { to: '/tasks', icon: '☑', label: 'Tasks' },
    { to: '/profile', icon: '☺', label: 'Profile' },
    ...(user?.role === 'admin'
      ? [{ to: '/admin', icon: '⚙', label: 'Admin' }]
      : []),
  ];

  return (
    <>
      {/* Mobile overlay — click to close sidebar */}
      {isOpen && (
        <div className="sidebar-overlay" onClick={onClose} />
      )}

      <aside className={`sidebar ${isOpen ? 'sidebar--open' : ''}`}>
        <div className="sidebar__header">
          <h2 className="sidebar__logo">TM</h2>
        </div>

        <nav className="sidebar__nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `sidebar__link ${isActive ? 'sidebar__link--active' : ''}`
              }
              onClick={onClose} // Close sidebar on mobile after navigation
            >
              <span className="sidebar__link-icon">{item.icon}</span>
              <span className="sidebar__link-label">{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar__footer">
          <p className="sidebar__footer-text">Task Manager v1.0</p>
        </div>
      </aside>
    </>
  );
}

export default Sidebar;
