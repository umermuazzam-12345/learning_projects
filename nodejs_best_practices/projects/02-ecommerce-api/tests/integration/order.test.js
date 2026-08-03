const request = require('supertest');
const app = require('../../src/app');
const { userOne, userOneToken, insertUsers } = require('../fixtures/user.fixture');
const { productOne, productOutOfStock, insertProducts } = require('../fixtures/product.fixture');

describe('Order Endpoints', () => {
  beforeEach(async () => {
    await insertUsers();
    await insertProducts();
  });

  const validOrder = () => ({
    items: [{ product: productOne._id.toString(), quantity: 2 }],
    shippingAddress: {
      street: '123 Main St',
      city: 'Springfield',
      state: 'IL',
      zipCode: '62701',
      country: 'US',
    },
  });

  describe('POST /api/v1/orders', () => {
    it('should create an order and decrease product stock', async () => {
      const res = await request(app)
        .post('/api/v1/orders')
        .set('Authorization', `Bearer ${userOneToken}`)
        .send(validOrder());

      expect(res.status).toBe(201);
      expect(res.body.data.items).toHaveLength(1);
      expect(res.body.data.totalAmount).toBe(productOne.price * 2);
      expect(res.body.data.status).toBe('pending');
    });

    it('should return 400 for out of stock product', async () => {
      const res = await request(app)
        .post('/api/v1/orders')
        .set('Authorization', `Bearer ${userOneToken}`)
        .send({
          items: [{ product: productOutOfStock._id.toString(), quantity: 1 }],
          shippingAddress: validOrder().shippingAddress,
        });

      expect(res.status).toBe(400);
      expect(res.body.message).toMatch(/insufficient stock/i);
    });

    it('should return 401 without auth', async () => {
      const res = await request(app).post('/api/v1/orders').send(validOrder());

      expect(res.status).toBe(401);
    });
  });

  describe('GET /api/v1/orders', () => {
    it('should return user orders', async () => {
      // Create an order first
      await request(app)
        .post('/api/v1/orders')
        .set('Authorization', `Bearer ${userOneToken}`)
        .send(validOrder());

      const res = await request(app)
        .get('/api/v1/orders')
        .set('Authorization', `Bearer ${userOneToken}`);

      expect(res.status).toBe(200);
      expect(res.body.data.results).toHaveLength(1);
    });
  });

  // TODO (Exercise 6): Add tests for:
  // - GET /api/v1/orders/:id (own order vs someone else's)
  // - PATCH /api/v1/orders/:id/status (admin only, valid transitions)
  // - Ordering multiple products at once
  // - Edge case: ordering more than available stock
});
