// Promote an existing user to admin role.
// Usage: node scripts/promoteAdmin.js <email>
// Or via npm: npm run promote-admin -- admin@example.com
//
// This is the bootstrap mechanism — every system needs SOME way to
// create the first admin. Common alternatives:
//   1. A seed script like this (simple, controlled)
//   2. An env var that auto-promotes a specific email on startup
//   3. The first-ever-registered user becomes admin
// Approach #1 is the safest for a real app: explicit, traceable, and
// requires server access (not exposed via the API).

require('dotenv').config();
const mongoose = require('mongoose');
const User = require('../models/User');

const email = process.argv[2];

if (!email) {
  console.error('Usage: node scripts/promoteAdmin.js <email>');
  process.exit(1);
}

(async () => {
  try {
    await mongoose.connect(process.env.MONGO_URI);

    const user = await User.findOneAndUpdate(
      { email: email.toLowerCase() },
      { role: 'admin' },
      { new: true }
    );

    if (!user) {
      console.error(`No user found with email: ${email}`);
      process.exit(1);
    }

    console.log(`✓ Promoted ${user.email} to admin (id: ${user._id})`);
    await mongoose.connection.close();
    process.exit(0);
  } catch (err) {
    console.error('Error:', err.message);
    process.exit(1);
  }
})();
