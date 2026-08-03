const mongoose = require('mongoose');

const connectDB = async () => {
  // strictQuery: false allows filtering by fields not in the schema.
  // Setting it explicitly silences the Mongoose 7+ deprecation warning.
  // In production you might set this to true for tighter control.
  mongoose.set('strictQuery', false);

  try {
    const conn = await mongoose.connect(process.env.MONGO_URI);

    console.log(`MongoDB Connected: ${conn.connection.host}`);
  } catch (error) {
    console.error(`MongoDB connection error: ${error.message}`);
    // Exit with failure code — there's no point running the server
    // if the database is unreachable.
    process.exit(1);
  }

  // ── Connection event listeners ──────────────────────────────────────
  // These fire AFTER the initial connection. They're useful for
  // monitoring long-running servers in production where the DB
  // connection might drop and reconnect.

  mongoose.connection.on('connected', () => {
    console.log('Mongoose connected to DB');
  });

  mongoose.connection.on('error', (err) => {
    console.error(`Mongoose connection error: ${err.message}`);
  });

  mongoose.connection.on('disconnected', () => {
    console.log('Mongoose disconnected from DB');
  });

  // Graceful shutdown — close the Mongoose connection when the Node
  // process is terminated (e.g. Ctrl+C). Without this the connection
  // can linger and cause issues in some environments.
  process.on('SIGINT', async () => {
    await mongoose.connection.close();
    console.log('Mongoose connection closed due to app termination');
    process.exit(0);
  });
};

module.exports = connectDB;
