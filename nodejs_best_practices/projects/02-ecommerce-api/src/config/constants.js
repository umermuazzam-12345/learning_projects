module.exports = {
  ROLES: {
    USER: 'user',
    ADMIN: 'admin',
  },
  ORDER_STATUS: {
    PENDING: 'pending',
    PROCESSING: 'processing',
    SHIPPED: 'shipped',
    DELIVERED: 'delivered',
    CANCELLED: 'cancelled',
  },
  PRODUCT_CATEGORIES: [
    'electronics',
    'clothing',
    'books',
    'home',
    'sports',
    'toys',
    'food',
    'other',
  ],
  PAGINATION: {
    DEFAULT_PAGE: 1,
    DEFAULT_LIMIT: 10,
    MAX_LIMIT: 100,
  },
};
