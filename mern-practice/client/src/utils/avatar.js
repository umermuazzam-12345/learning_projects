// Backend serves uploads at /uploads/<filename>. The API baseURL is
// http://localhost:5000/api, so we derive the upload URL by stripping /api.
const UPLOAD_BASE = (process.env.REACT_APP_API_URL || 'http://localhost:5000/api')
  .replace(/\/api\/?$/, '') + '/uploads';

// Returns a usable <img src> for a stored avatar filename.
// Returns null when there is no real avatar (so the caller can render
// initials instead). The schema default 'default-avatar.png' counts as
// "no avatar" because that file doesn't actually exist on disk.
export function getAvatarUrl(filename) {
  if (!filename || filename === 'default-avatar.png') return null;
  if (/^https?:\/\//i.test(filename)) return filename;
  return `${UPLOAD_BASE}/${filename}`;
}
