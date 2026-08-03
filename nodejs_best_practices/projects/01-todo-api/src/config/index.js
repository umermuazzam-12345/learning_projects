const dotenv = require('dotenv');
const path = require('path');

dotenv.config({ path: path.resolve(process.cwd(), '.env') });

// TODO (Exercise 2): Add Joi validation for these environment variables.
// Right now, if JWT_SECRET is missing the app starts but fails at runtime.
// See guide section 02 for the pattern.

module.exports = {
  env: process.env.NODE_ENV || 'development',
  port: parseInt(process.env.PORT, 10) || 5000,
  mongoose: {
    url: process.env.MONGODB_URI || 'mongodb://localhost:27017/todo-api',
  },
  jwt: {
    secret: process.env.JWT_SECRET || 'unsafe-default-secret',
    expiresIn: process.env.JWT_EXPIRES_IN || '7d',
  },
  clientUrl: process.env.CLIENT_URL || 'http://localhost:3000',
};
