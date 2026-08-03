module.exports = {
  testEnvironment: 'node',
  testMatch: ['**/tests/**/*.test.js'],
  setupFilesAfterSetup: ['./tests/setup.js'],
  testTimeout: 15000,
  coveragePathIgnorePatterns: ['/node_modules/', '/tests/'],
};
