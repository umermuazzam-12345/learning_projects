const request = require('supertest');
const app = require('../../src/app');

// Helper: register and get token
const getAuthToken = async () => {
  const res = await request(app)
    .post('/api/v1/auth/register')
    .send({ name: 'Test User', email: 'test@example.com', password: 'password123' });
  return res.body.data.token;
};

describe('Todo Endpoints', () => {
  let token;

  beforeEach(async () => {
    token = await getAuthToken();
  });

  describe('POST /api/v1/todos', () => {
    it('should create a todo', async () => {
      const res = await request(app)
        .post('/api/v1/todos')
        .set('Authorization', `Bearer ${token}`)
        .send({ title: 'Learn Node.js', priority: 'high' });

      expect(res.status).toBe(201);
      expect(res.body.data.title).toBe('Learn Node.js');
      expect(res.body.data.completed).toBe(false);
      expect(res.body.data.priority).toBe('high');
    });

    it('should return 401 without token', async () => {
      const res = await request(app)
        .post('/api/v1/todos')
        .send({ title: 'Learn Node.js' });

      expect(res.status).toBe(401);
    });

    it('should return 400 for missing title', async () => {
      const res = await request(app)
        .post('/api/v1/todos')
        .set('Authorization', `Bearer ${token}`)
        .send({ description: 'No title provided' });

      expect(res.status).toBe(400);
    });
  });

  describe('GET /api/v1/todos', () => {
    it('should return user todos', async () => {
      // Create two todos
      await request(app)
        .post('/api/v1/todos')
        .set('Authorization', `Bearer ${token}`)
        .send({ title: 'Todo 1' });
      await request(app)
        .post('/api/v1/todos')
        .set('Authorization', `Bearer ${token}`)
        .send({ title: 'Todo 2' });

      const res = await request(app)
        .get('/api/v1/todos')
        .set('Authorization', `Bearer ${token}`);

      expect(res.status).toBe(200);
      expect(res.body.data).toHaveLength(2);
    });
  });

  describe('DELETE /api/v1/todos/:id', () => {
    it('should delete a todo', async () => {
      const createRes = await request(app)
        .post('/api/v1/todos')
        .set('Authorization', `Bearer ${token}`)
        .send({ title: 'Delete me' });

      const todoId = createRes.body.data._id;

      const res = await request(app)
        .delete(`/api/v1/todos/${todoId}`)
        .set('Authorization', `Bearer ${token}`);

      expect(res.status).toBe(200);
    });

    it('should return 404 for non-existent todo', async () => {
      const res = await request(app)
        .delete('/api/v1/todos/507f1f77bcf86cd799439011')
        .set('Authorization', `Bearer ${token}`);

      expect(res.status).toBe(404);
    });
  });

  // TODO (Exercise 5): Add more tests:
  // - GET /api/v1/todos/:id — happy path and 404
  // - Test that users can only see their own todos (create second user)
  // - Test pagination once you implement it
  // - Test filtering by completed status
});
