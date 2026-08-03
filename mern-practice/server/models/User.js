const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');

const UserSchema = new mongoose.Schema({
  name: {
    type: String,
    required: [true, 'Please add a name'],
    trim: true,
    maxlength: [50, 'Name cannot exceed 50 characters'],
  },
  email: {
    type: String,
    required: [true, 'Please add an email'],
    unique: true,
    lowercase: true, // Normalise before saving — "John@Mail.COM" becomes "john@mail.com"
    match: [
      /^\w+([.-]?\w+)*@\w+([.-]?\w+)*(\.\w{2,3})+$/,
      'Please add a valid email',
    ],
  },
  password: {
    type: String,
    required: [true, 'Please add a password'],
    minlength: [6, 'Password must be at least 6 characters'],
    // select: false means this field is excluded from query results by
    // default. You have to explicitly ask for it with .select('+password').
    // This prevents accidentally leaking hashed passwords in API responses.
    select: false,
  },
  avatar: {
    type: String,
    default: 'default-avatar.png',
  },
  role: {
    type: String,
    enum: ['user', 'admin'],
    default: 'user',
  },
  createdAt: {
    type: Date,
    default: Date.now,
  },
});

// ── Pre-save hook — hash password ────────────────────────────────────
// Runs before every .save(). We only hash if the password field was
// modified — otherwise updating a user's name would re-hash the already
// hashed password, corrupting it.
UserSchema.pre('save', async function (next) {
  if (!this.isModified('password')) {
    return next();
  }

  // Salt rounds = 10 is a good balance between security and speed.
  // Higher values are more resistant to brute-force but slow down
  // registration/login. 10 takes ~80ms on modern hardware.
  const salt = await bcrypt.genSalt(10);
  this.password = await bcrypt.hash(this.password, salt);
  next();
});

// ── Instance method — compare password ───────────────────────────────
// Defined on the schema so every User document gets this method.
// We use an instance method (not a static) because we need access to
// `this.password` — the specific user's stored hash.
UserSchema.methods.matchPassword = async function (enteredPassword) {
  return await bcrypt.compare(enteredPassword, this.password);
};

// ── Instance method — generate JWT ───────────────────────────────────
// Encapsulated on the model so the controller doesn't need to know
// about JWT internals. If you ever change your token strategy (e.g.
// add roles to the payload), you only change it here.
UserSchema.methods.getSignedJwtToken = function () {
  return jwt.sign(
    { id: this._id }, // Payload — keep it minimal
    process.env.JWT_SECRET,
    { expiresIn: process.env.JWT_EXPIRE }
  );
};

module.exports = mongoose.model('User', UserSchema);
