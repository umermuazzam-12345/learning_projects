import React, { useEffect } from 'react';
import { createPortal } from 'react-dom';

/**
 * Modal — Reusable modal component using React Portal.
 *
 * LEARNING NOTE: Why createPortal?
 *
 * Normally, a component renders inside its parent DOM node. But modals
 * should render at the TOP of the DOM tree (outside #root) because:
 *
 * 1. CSS z-index issues: A modal inside a parent with overflow:hidden
 *    or a lower stacking context would get clipped. Portal avoids this.
 *
 * 2. Accessibility: Screen readers expect modals to be top-level elements.
 *
 * 3. Event bubbling still works! Even though the modal is rendered in
 *    a different DOM node (#modal-root), React events still bubble up
 *    through the React component tree (not the DOM tree). This means
 *    context providers and error boundaries still work.
 *
 * HOW IT WORKS:
 * - createPortal(children, domNode) renders children into domNode
 * - We render into #modal-root (defined in index.html)
 * - The component is still part of the React tree (context, events work)
 * - Only the DOM placement is different
 *
 * @param {boolean} isOpen - Whether the modal is visible
 * @param {function} onClose - Called when user clicks overlay or close button
 * @param {string} title - Modal title
 * @param {React.ReactNode} children - Modal body content
 * @param {string} size - 'small' | 'medium' | 'large'
 */
function Modal({ isOpen, onClose, title, children, size = 'medium' }) {
  // Prevent body scrolling when modal is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    }
    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [isOpen]);

  // Close on Escape key press
  useEffect(() => {
    const handleEsc = (e) => {
      if (e.key === 'Escape') onClose();
    };
    if (isOpen) {
      document.addEventListener('keydown', handleEsc);
    }
    return () => document.removeEventListener('keydown', handleEsc);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  /**
   * LEARNING NOTE: Clicking the overlay closes the modal, but
   * e.stopPropagation() on the modal content prevents clicks
   * INSIDE the modal from triggering the overlay's onClick.
   */
  return createPortal(
    <div className="modal-overlay" onClick={onClose}>
      <div
        className={`modal modal--${size}`}
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
      >
        <div className="modal__header">
          <h2 id="modal-title" className="modal__title">
            {title}
          </h2>
          <button
            className="modal__close"
            onClick={onClose}
            aria-label="Close modal"
          >
            &times;
          </button>
        </div>
        <div className="modal__body">{children}</div>
      </div>
    </div>,
    document.getElementById('modal-root')
  );
}

export default Modal;
