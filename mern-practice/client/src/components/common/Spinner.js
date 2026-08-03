import React from 'react';

/**
 * Spinner — A simple CSS-based loading spinner.
 *
 * LEARNING NOTE: This is a "presentational" (or "dumb") component.
 * It has no state or side effects — just receives props and renders UI.
 * This makes it highly reusable and easy to test.
 *
 * The animation is defined in App.css using @keyframes.
 */
function Spinner({ size = 'medium', className = '' }) {
  return (
    <div className={`spinner-container ${className}`}>
      <div className={`spinner spinner--${size}`} />
    </div>
  );
}

export default Spinner;
