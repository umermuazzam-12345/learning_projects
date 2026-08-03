const app = require('./app');
const config = require('./config');
const { connectDB } = require('./config/db');

let server;

const startServer = async () => {
  await connectDB();

  server = app.listen(config.port, () => {
    console.log(`Server running on port ${config.port} in ${config.env} mode`);
    console.log(`Health check: http://localhost:${config.port}/health`);
  });
};

startServer();

// Graceful shutdown
process.on('unhandledRejection', (reason) => {
  console.error('Unhandled Rejection:', reason);
  if (server) {
    server.close(() => process.exit(1));
  } else {
    process.exit(1);
  }
});

process.on('SIGTERM', () => {
  console.log('SIGTERM received. Shutting down...');
  if (server) {
    server.close(() => process.exit(0));
  }
});
