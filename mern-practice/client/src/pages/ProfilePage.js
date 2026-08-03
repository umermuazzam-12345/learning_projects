import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import Alert from '../components/common/Alert';
import api from '../utils/api';
import { getAvatarUrl } from '../utils/avatar';

/**
 * ProfilePage — User profile view and edit page.
 *
 * LEARNING NOTE: This page demonstrates:
 * 1. File upload handling (avatar)
 * 2. FormData API for multipart/form-data (file uploads)
 * 3. Optimistic UI update pattern
 * 4. Local state for forms that update global (context) state
 */
function ProfilePage() {
  const { user, loadUser } = useAuth();

  const [editMode, setEditMode] = useState(false);
  const [formData, setFormData] = useState({
    name: user?.name || '',
    email: user?.email || '',
  });
  const [avatar, setAvatar] = useState(null);
  const [avatarPreview, setAvatarPreview] = useState(null);
  const [alert, setAlert] = useState(null);
  const [saving, setSaving] = useState(false);
  const [errors, setErrors] = useState({});

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
  };

  /**
   * LEARNING NOTE: File input handling.
   * Files are accessed via e.target.files (a FileList).
   * We create a preview URL with URL.createObjectURL() so the user
   * can see the image before uploading.
   *
   * FormData is used to send files to the server because JSON.stringify
   * cannot handle binary file data. FormData uses multipart/form-data
   * encoding automatically.
   */
  const handleAvatarChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      // Validate file type
      if (!file.type.startsWith('image/')) {
        setAlert({ type: 'error', message: 'Please select an image file.' });
        return;
      }
      // Validate file size (max 2MB)
      if (file.size > 2 * 1024 * 1024) {
        setAlert({
          type: 'error',
          message: 'Image must be less than 2MB.',
        });
        return;
      }
      setAvatar(file);
      setAvatarPreview(URL.createObjectURL(file));
    }
  };

  const validate = () => {
    const newErrors = {};
    if (!formData.name.trim()) {
      newErrors.name = 'Name is required';
    }
    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Email is invalid';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setSaving(true);
    try {
      // Update profile info
      await api.put('/auth/profile', {
        name: formData.name,
        email: formData.email,
      });

      // Upload avatar if selected
      if (avatar) {
        const avatarData = new FormData();
        avatarData.append('avatar', avatar);
        await api.put('/auth/avatar', avatarData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
      }

      // Reload user data from server to get updated info
      await loadUser();
      setEditMode(false);
      setAvatar(null);
      setAvatarPreview(null);
      setAlert({ type: 'success', message: 'Profile updated successfully!' });
    } catch (err) {
      setAlert({
        type: 'error',
        message: err.response?.data?.message || 'Failed to update profile.',
      });
    } finally {
      setSaving(false);
    }
  };

  const handleCancel = () => {
    setEditMode(false);
    setFormData({
      name: user?.name || '',
      email: user?.email || '',
    });
    setAvatar(null);
    setAvatarPreview(null);
    setErrors({});
  };

  const getInitials = (name) => {
    if (!name) return '?';
    return name
      .split(' ')
      .map((n) => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <div className="profile-page">
      <h1 className="page-title">Profile</h1>

      {alert && (
        <Alert
          type={alert.type}
          message={alert.message}
          autoClose={3000}
          onClose={() => setAlert(null)}
        />
      )}

      <div className="profile-card">
        {/* Avatar Section */}
        <div className="profile-card__avatar-section">
          <div className="profile-avatar profile-avatar--large">
            {(() => {
              const src = avatarPreview || getAvatarUrl(user?.avatar);
              return src ? (
                <img
                  src={src}
                  alt={user?.name}
                  className="profile-avatar__image"
                />
              ) : (
                <span className="profile-avatar__initials">
                  {getInitials(user?.name)}
                </span>
              );
            })()}
          </div>

          {editMode && (
            <div className="profile-card__avatar-upload">
              <label htmlFor="avatar-upload" className="btn btn--ghost btn--small">
                Change Avatar
              </label>
              <input
                type="file"
                id="avatar-upload"
                accept="image/*"
                onChange={handleAvatarChange}
                className="sr-only"
              />
              {avatar && (
                <span className="profile-card__file-name">{avatar.name}</span>
              )}
            </div>
          )}
        </div>

        {/* Profile Info */}
        {editMode ? (
          <form className="profile-form" onSubmit={handleSubmit}>
            <div className={`form-group ${errors.name ? 'form-group--error' : ''}`}>
              <label htmlFor="name" className="form-label">
                Full Name
              </label>
              <input
                type="text"
                id="name"
                name="name"
                className="form-input"
                value={formData.name}
                onChange={handleChange}
                disabled={saving}
              />
              {errors.name && <span className="form-error">{errors.name}</span>}
            </div>

            <div className={`form-group ${errors.email ? 'form-group--error' : ''}`}>
              <label htmlFor="email" className="form-label">
                Email
              </label>
              <input
                type="email"
                id="email"
                name="email"
                className="form-input"
                value={formData.email}
                onChange={handleChange}
                disabled={saving}
              />
              {errors.email && (
                <span className="form-error">{errors.email}</span>
              )}
            </div>

            <div className="form-actions">
              <button
                type="submit"
                className="btn btn--primary"
                disabled={saving}
              >
                {saving ? 'Saving...' : 'Save Changes'}
              </button>
              <button
                type="button"
                className="btn btn--ghost"
                onClick={handleCancel}
                disabled={saving}
              >
                Cancel
              </button>
            </div>
          </form>
        ) : (
          <div className="profile-info">
            <div className="profile-info__field">
              <span className="profile-info__label">Full Name</span>
              <span className="profile-info__value">{user?.name || 'N/A'}</span>
            </div>
            <div className="profile-info__field">
              <span className="profile-info__label">Email</span>
              <span className="profile-info__value">
                {user?.email || 'N/A'}
              </span>
            </div>
            <div className="profile-info__field">
              <span className="profile-info__label">Member Since</span>
              <span className="profile-info__value">
                {user?.createdAt
                  ? new Date(user.createdAt).toLocaleDateString('en-US', {
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric',
                    })
                  : 'N/A'}
              </span>
            </div>
            <button
              className="btn btn--primary"
              onClick={() => setEditMode(true)}
            >
              Edit Profile
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default ProfilePage;
