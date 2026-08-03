import React, { useState, useEffect } from 'react';

/**
 * Alert — Dismissible notification component.
 *
 * LEARNING NOTE: This component demonstrates:
 * 1. Controlled dismissal with internal state
 * 2. Auto-dismiss with useEffect + setTimeout
 * 3. Conditional rendering (returns null when dismissed)
 * 4. Dynamic className based on props (type)
 *
 * @param {string} type - 'success' | 'error' | 'warning' | 'info'
 * @param {string} message - The alert text
 * @param {boolean} dismissible - Show close button?
 * @param {number} autoClose - Auto-dismiss after ms (0 = no auto-close)
 * @param {function} onClose - Optional callback when dismissed
 */
function Alert({
  type = 'info',
  message,
  dismissible = true,
  autoClose = 0,
  onClose,
}) {
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    // Reset visibility when message changes
    setVisible(true);

    if (autoClose > 0) {
      const timer = setTimeout(() => {
        setVisible(false);
        if (onClose) onClose();
      }, autoClose);

      // LEARNING NOTE: Always clean up timers to prevent memory leaks
      // and state updates on unmounted components.
      return () => clearTimeout(timer);
    }
  }, [message, autoClose, onClose]);

  // LEARNING NOTE: Returning null removes the component from the DOM.
  // This is called "conditional rendering".
  if (!visible || !message) return null;

  const handleDismiss = () => {
    setVisible(false);
    if (onClose) onClose();
  };

  // Icon mapping for each alert type
  const icons = {
    success: '\u2713',
    error: '\u2717',
    warning: '\u26A0',
    info: '\u2139',
  };

  return (
    <div className={`alert alert--${type}`} role="alert">
      <span className="alert__icon">{icons[type]}</span>
      <span className="alert__message">{message}</span>
      {dismissible && (
        <button
          className="alert__close"
          onClick={handleDismiss}
          aria-label="Dismiss alert"
        >
          &times;
        </button>
      )}
    </div>
  );
}

export default Alert;
