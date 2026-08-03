import React, { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import Navbar from './Navbar';
import Sidebar from './Sidebar';
import { useTask } from '../../context/TaskContext';

/**
 * Layout — Wraps protected pages with Navbar + Sidebar + main content.
 *
 * LEARNING NOTE: The Layout component pattern.
 * Instead of importing Navbar and Sidebar in every page, we wrap
 * pages in a Layout component. This is called the "composition" pattern.
 *
 * React Router's <Outlet> or wrapping children makes this clean:
 *   <Layout>
 *     <DashboardPage />   ← renders as {children}
 *   </Layout>
 *
 * This is similar to layouts in Next.js, but done manually with
 * component composition.
 */
function Layout({ children }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const navigate = useNavigate();
  const { setFilters } = useTask();

  /**
   * LEARNING NOTE: useCallback memoizes these handlers.
   * Without it, new function references would be created on each render
   * and passed to Navbar/Sidebar, causing them to re-render unnecessarily
   * (if they use React.memo).
   */
  const toggleSidebar = useCallback(() => {
    setSidebarOpen((prev) => !prev);
  }, []);

  const closeSidebar = useCallback(() => {
    setSidebarOpen(false);
  }, []);

  const handleSearch = useCallback(
    (searchTerm) => {
      // Ignore the empty value the debounced input emits on mount —
      // otherwise navigating between pages (which remounts the Navbar)
      // would clobber an active search. Clearing is done from the
      // Tasks page's own filter controls.
      if (!searchTerm) return;

      // Push the term into the shared TaskContext filters. TaskFilters
      // on the Tasks page watches these filters and re-fetches.
      setFilters({ search: searchTerm });

      // The dashboard has no full task list, so send the user to the
      // Tasks page to see the filtered results.
      navigate('/tasks');
    },
    [setFilters, navigate]
  );

  return (
    <div className="layout">
      <Sidebar isOpen={sidebarOpen} onClose={closeSidebar} />
      <div className="layout__main">
        <Navbar
          onSearch={handleSearch}
          onToggleSidebar={toggleSidebar}
        />
        <main className="layout__content">{children}</main>
      </div>
    </div>
  );
}

export default Layout;
