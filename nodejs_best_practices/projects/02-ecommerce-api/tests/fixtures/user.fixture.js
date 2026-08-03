const mongoose = require('mongoose');
const jwt = require('jsonwebtoken');
const User = require('../../src/models/user.model');

// Use a test-safe secret
const JWT_SECRET = process.env.JWT_SECRET || 'test-secret-at-least-32-characters-long';

const userOne = {
  _id: new mongoose.Types.ObjectId(),
  name: 'Alice',
  email: 'alice@example.com',
  password: 'Password123',
  role: 'user',
};

const admin = {
  _id: new mongoose.Types.ObjectId(),
  name: 'Admin User',
  email: 'admin@example.com',
  password: 'Password123',
  role: 'admin',
};

const generateToken = (userId) => {
  return jwt.sign({ id: userId }, JWT_SECRET, { expiresIn: '1h' });
};

const userOneToken = generateToken(userOne._id);
const adminToken = generateToken(admin._id);

// Helper to insert test users into DB
const insertUsers = async () => {
  await User.create([userOne, admin]);
};

module.exports = {
  userOne,
  admin,
  userOneToken,
  adminToken,
  insertUsers,
};
