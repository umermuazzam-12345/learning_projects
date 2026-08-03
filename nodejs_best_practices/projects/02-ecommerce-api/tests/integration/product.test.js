const request = require('supertest');
const app = require('../../src/app');
const { admin, adminToken, userOneToken, insertUsers } = require('../fixtures/user.fixture');
const { productOne, insertProducts } = require('../fixtures/product.fixture');

describe('Product Endpoints', () => {
  beforeEach(async () => {
    await insertUsers();
    await insertProducts();
  });

  describe('GET /api/v1/products', () => {
    it('should return paginated products', async () => {
      const res = await request(app).get('/api/v1/products');

      expect(res.status).toBe(200);
      expect(res.body.success).toBe(true);
      expect(res.body.data.results).toBeDefined();
      expect(res.body.data.pagination).toBeDefined();
      expect(res.body.data.results.length).toBeGreaterThan(0);
    });

    it('should filter products by category', async () => {
      const res = await request(app).get('/api/v1/products?category=electronics');

      expect(res.status).toBe(200);
      res.body.data.results.forEach((product) => {
        expect(product.category).toBe('electronics');
      });
    });

    it('should filter products by price range', async () => {
      const res = await request(app).get('/api/v1/products?minPrice=50&maxPrice=100');

      expect(res.status).toBe(200);
      res.body.data.results.forEach((product) => {
        expect(product.price).toBeGreaterThanOrEqual(50);
        expect(product.price).toBeLessThanOrEqual(100);
      });
    });
  });

  describe('GET /api/v1/products/:id', () => {
    it('should return a single product', async () => {
      const res = await request(app).get(`/api/v1/products/${productOne._id}`);

      expect(res.status).toBe(200);
      expect(res.body.data.name).toBe(productOne.name);
    });

    it('should return 404 for non-existent product', async () => {
      const res = await request(app).get('/api/v1/products/507f1f77bcf86cd799439011');

      expect(res.status).toBe(404);
    });
  });

  describe('POST /api/v1/products', () => {
    it('should create product when admin', async () => {
      const res = await request(app)
        .post('/api/v1/products')
        .set('Authorization', `Bearer ${adminToken}`)
        .send({
          name: 'New Product',
          description: 'A brand new product',
          price: 49.99,
          category: 'electronics',
          stock: 100,
        });

      expect(res.status).toBe(201);
      expect(res.body.data.name).toBe('New Product');
    });

    it('should return 403 for non-admin users', async () => {
      const res = await request(app)
        .post('/api/v1/products')
        .set('Authorization', `Bearer ${userOneToken}`)
        .send({
          name: 'Sneaky Product',
          description: 'Trying to create as regular user',
          price: 9.99,
          category: 'electronics',
        });

      expect(res.status).toBe(403);
    });

    it('should return 401 without auth token', async () => {
      const res = await request(app)
        .post('/api/v1/products')
        .send({ name: 'No Auth Product' });

      expect(res.status).toBe(401);
    });
  });

  // TODO (Exercise 6): Add tests for:
  // - PUT /api/v1/products/:id (update)
  // - DELETE /api/v1/products/:id (delete)
  // - Validation errors (missing required fields, invalid category, etc.)
  // - Search functionality
});
