import React, { useMemo } from 'react';

/**
 * Pagination — Page navigation component.
 *
 * LEARNING NOTE: useMemo is used here to avoid recalculating the
 * page numbers array on every render. It only recalculates when
 * currentPage or totalPages changes.
 *
 * useMemo vs useCallback:
 * - useMemo: memoizes a COMPUTED VALUE (returns the result)
 * - useCallback: memoizes a FUNCTION REFERENCE (returns the function)
 * - useMemo(() => fn) === useCallback(fn) — but semantically different
 *
 * @param {number} currentPage - Currently active page
 * @param {number} totalPages - Total number of pages
 * @param {function} onPageChange - Called with new page number
 */
function Pagination({ currentPage, totalPages, onPageChange }) {
  /**
   * LEARNING NOTE: This generates the page numbers to display.
   * For many pages, we show a window around the current page with
   * ellipsis (...) for gaps. This is a common UX pattern.
   */
  const pages = useMemo(() => {
    const pageNumbers = [];
    const maxVisible = 5; // Max page buttons to show

    if (totalPages <= maxVisible) {
      // Show all pages if total is small
      for (let i = 1; i <= totalPages; i++) {
        pageNumbers.push(i);
      }
    } else {
      // Always show first page
      pageNumbers.push(1);

      // Calculate window around current page
      let start = Math.max(2, currentPage - 1);
      let end = Math.min(totalPages - 1, currentPage + 1);

      // Adjust window if at the edges
      if (currentPage <= 2) {
        end = 4;
      }
      if (currentPage >= totalPages - 1) {
        start = totalPages - 3;
      }

      // Add ellipsis before window if needed
      if (start > 2) {
        pageNumbers.push('...');
      }

      // Add window pages
      for (let i = start; i <= end; i++) {
        pageNumbers.push(i);
      }

      // Add ellipsis after window if needed
      if (end < totalPages - 1) {
        pageNumbers.push('...');
      }

      // Always show last page
      pageNumbers.push(totalPages);
    }

    return pageNumbers;
  }, [currentPage, totalPages]);

  if (totalPages <= 1) return null;

  return (
    <nav className="pagination" aria-label="Pagination">
      {/* Previous button */}
      <button
        className="pagination__btn"
        onClick={() => onPageChange(currentPage - 1)}
        disabled={currentPage === 1}
        aria-label="Previous page"
      >
        &laquo; Prev
      </button>

      {/* Page numbers */}
      {pages.map((page, index) =>
        page === '...' ? (
          <span key={`ellipsis-${index}`} className="pagination__ellipsis">
            ...
          </span>
        ) : (
          <button
            key={page}
            className={`pagination__btn pagination__page ${
              page === currentPage ? 'pagination__page--active' : ''
            }`}
            onClick={() => onPageChange(page)}
            aria-current={page === currentPage ? 'page' : undefined}
          >
            {page}
          </button>
        )
      )}

      {/* Next button */}
      <button
        className="pagination__btn"
        onClick={() => onPageChange(currentPage + 1)}
        disabled={currentPage === totalPages}
        aria-label="Next page"
      >
        Next &raquo;
      </button>
    </nav>
  );
}

export default Pagination;
