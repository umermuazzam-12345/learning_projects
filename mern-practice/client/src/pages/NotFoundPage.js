import React from 'react';
import { Link } from 'react-router-dom';

/**
 * NotFoundPage — 404 page for unmatched routes.
 *
 * LEARNING NOTE: This is rendered by the catch-all route: <Route path="*" ...>
 * The "*" path matches anything that didn't match a previous route.
 * This is a common pattern for handling 404s in SPAs.
 */
function NotFoundPage() {
  return (
    <div className="not-found-page">
      <div className="not-found-page__content">
        <h1 className="not-found-page__code">404</h1>
        <h2 className="not-found-page__title">Page Not Found</h2>
        <p className="not-found-page__text">
          The page you're looking for doesn't exist or has been moved.
        </p>
        <Link to="/dashboard" className="btn btn--primary">
          Go to Dashboard
        </Link>
      </div>
    </div>
  );
}

export default NotFoundPage;
