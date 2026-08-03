// Seed the database with sample tasks for testing pagination,
// filtering, sorting, and stats.
//
// Usage:
//   node scripts/seedTasks.js                  → seeds for ALL users (default 40 each)
//   node scripts/seedTasks.js <email>          → seeds for one user
//   node scripts/seedTasks.js <email> <count>  → custom count
//
// By default it does NOT wipe existing tasks — pass --fresh to clear
// a user's tasks first.

require('dotenv').config();
const mongoose = require('mongoose');
const User = require('../models/User');
const Task = require('../models/Task');

const STATUSES = ['todo', 'in-progress', 'done'];
const PRIORITIES = ['low', 'medium', 'high'];
const TAG_POOL = [
  'frontend', 'backend', 'bug', 'feature', 'urgent', 'docs',
  'design', 'testing', 'devops', 'research', 'refactor', 'api',
];

const TITLES = [
  'Set up CI/CD pipeline',
  'Fix login redirect bug',
  'Write unit tests for auth',
  'Design dashboard mockups',
  'Optimize database queries',
  'Implement dark mode',
  'Refactor task controller',
  'Add pagination to user list',
  'Update API documentation',
  'Migrate to MongoDB Atlas',
  'Review pull request #42',
  'Deploy staging environment',
  'Fix responsive layout on mobile',
  'Add input validation',
  'Set up error monitoring',
  'Create onboarding flow',
  'Integrate payment gateway',
  'Build notification system',
  'Audit security vulnerabilities',
  'Improve page load speed',
  'Add search functionality',
  'Configure CORS settings',
  'Write seed scripts',
  'Implement file uploads',
  'Add role-based access control',
  'Set up Redis caching',
  'Create admin panel',
  'Fix memory leak in worker',
  'Add email verification',
  'Schedule database backups',
];

// Random helpers
const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
const randInt = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

// Random due date within +/- 20 days of now (some overdue, some upcoming)
const randomDueDate = () => {
  const offsetDays = randInt(-20, 20);
  const d = new Date();
  d.setDate(d.getDate() + offsetDays);
  return d;
};

const randomTags = () => {
  const count = randInt(0, 3);
  const tags = new Set();
  while (tags.size < count) tags.add(pick(TAG_POOL));
  return [...tags];
};

function buildTask(userId, i) {
  const status = pick(STATUSES);
  return {
    title: `${pick(TITLES)} #${i + 1}`,
    description:
      Math.random() > 0.3
        ? 'Auto-generated sample task for testing filtering, sorting, and pagination.'
        : undefined,
    status,
    priority: pick(PRIORITIES),
    // Done tasks usually shouldn't be "overdue" — give some a past date anyway
    dueDate: Math.random() > 0.2 ? randomDueDate() : undefined,
    tags: randomTags(),
    user: userId,
  };
}

(async () => {
  try {
    await mongoose.connect(process.env.MONGO_URI);

    const args = process.argv.slice(2).filter((a) => a !== '--fresh');
    const fresh = process.argv.includes('--fresh');
    const email = args[0];
    const count = parseInt(args[1], 10) || 40;

    // Determine target users
    let users;
    if (email) {
      const user = await User.findOne({ email: email.toLowerCase() });
      if (!user) {
        console.error(`No user found with email: ${email}`);
        process.exit(1);
      }
      users = [user];
    } else {
      users = await User.find();
      if (users.length === 0) {
        console.error('No users in the database. Register a user first.');
        process.exit(1);
      }
    }

    for (const user of users) {
      if (fresh) {
        const del = await Task.deleteMany({ user: user._id });
        console.log(`  Cleared ${del.deletedCount} existing tasks for ${user.email}`);
      }

      const tasks = Array.from({ length: count }, (_, i) => buildTask(user._id, i));
      await Task.insertMany(tasks);
      console.log(`✓ Inserted ${count} tasks for ${user.email}`);
    }

    const total = await Task.countDocuments();
    console.log(`\nDone. Total tasks in DB: ${total}`);
    await mongoose.connection.close();
    process.exit(0);
  } catch (err) {
    console.error('Error:', err.message);
    process.exit(1);
  }
})();
