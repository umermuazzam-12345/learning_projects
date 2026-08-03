const multer = require('multer');
const path = require('path');

// ── Storage configuration ────────────────────────────────────────────
// diskStorage gives us control over the filename and destination.
// The default memoryStorage keeps files in RAM as Buffers, which is
// fine for small files but risky for large uploads (can crash the process).
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    // Files go to the uploads/ directory at the project root.
    // Make sure this directory exists — we create it in server.js
    // or you can create it manually.
    cb(null, 'uploads/');
  },
  filename: function (req, file, cb) {
    // Prefix with a timestamp to avoid name collisions. Two users
    // uploading "screenshot.png" at different times will get different
    // filenames. We also keep the original extension for MIME detection.
    const uniqueName = `${Date.now()}-${file.originalname}`;
    cb(null, uniqueName);
  },
});

// ── File filter — images only ────────────────────────────────────────
// Restricts uploads to image types. Without this, users could upload
// executables, scripts, or other dangerous files. Always validate on
// the server — client-side validation is easily bypassed.
const fileFilter = (req, file, cb) => {
  const allowedTypes = /jpeg|jpg|png|gif|webp/;

  // Check both the MIME type and the file extension. MIME type comes
  // from the client and can be spoofed, but the extension check adds
  // another layer. For truly secure validation, you'd also inspect
  // the file's magic bytes after upload.
  const extname = allowedTypes.test(
    path.extname(file.originalname).toLowerCase()
  );
  const mimetype = allowedTypes.test(file.mimetype);

  if (extname && mimetype) {
    cb(null, true); // Accept the file
  } else {
    cb(new Error('Only image files (jpeg, jpg, png, gif, webp) are allowed'), false);
  }
};

// ── Multer instance ──────────────────────────────────────────────────
const upload = multer({
  storage,
  fileFilter,
  limits: {
    fileSize: 5 * 1024 * 1024, // 5 MB — prevents large uploads from
    // consuming disk space or bandwidth. Adjust based on your use case.
  },
});

module.exports = upload;
