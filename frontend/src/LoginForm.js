import React, { useState } from 'react';
import { useAuth } from './AuthContext';
import './LoginForm.css';

const LoginForm = ({ onSwitchToRegister, onShowProgress }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const [isParentModalOpen, setIsParentModalOpen] = useState(false);
  const [learningKey, setLearningKey] = useState('');
  const [keyError, setKeyError] = useState('');

  const { login } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    const result = await login(username, password);
    if (!result.success) {
      setError(result.error);
    }

    setLoading(false);
  };

  const handleLearningKeySubmit = (e) => {
    e.preventDefault();

    if (!learningKey.trim()) {
      setKeyError('Please enter a learning key');
      return;
    }

    console.log('Linked with key:', learningKey);
    onShowProgress();

    setIsParentModalOpen(false);
    setLearningKey('');
    setKeyError('');
  };

  const openParentModal = () => {
    setIsParentModalOpen(true);
    setLearningKey('');
    setKeyError('');
  };

  const closeModal = () => {
    setIsParentModalOpen(false);
    setLearningKey('');
    setKeyError('');
  };

  return (
    <div className="auth-form">
      <div className="auth-header">
        <h2 className="auth-title">Pick up where your brain left off.</h2>
        
      </div>

      <form onSubmit={handleSubmit} className="auth-form-body">
        <div className="form-group">
          <label htmlFor="username" className="form-label">Username</label>
          <input
            type="text"
            id="username"
            className="form-input"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Enter your username"
            required
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <div className="form-label-row">
            <label htmlFor="password" className="form-label">Password</label>
            {/* optional future “Forgot?” link if you wire it up */}
            {/* <button type="button" className="inline-link">Forgot?</button> */}
          </div>
          <input
            type="password"
            id="password"
            className="form-input"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter your password"
            required
            disabled={loading}
          />
        </div>

        {error && <div className="error-message">{error}</div>}

        <button
          type="submit"
          disabled={loading}
          className="auth-button primary-button"
        >
          {loading ? 'Logging in…' : 'Continue'}
        </button>
      </form>

      <div className="auth-meta-row">
        <p className="auth-switch">
          New here?{' '}
          <button
            type="button"
            onClick={onSwitchToRegister}
            className="link-button"
            disabled={loading}
          >
            Create an account
          </button>
        </p>
      </div>

      <div className="auth-divider">
        <span className="divider-line" />
        <span className="divider-text">Are you a parent?</span>
        <span className="divider-line" />
      </div>

      <div className="auth-footer">
        <button
          type="button"
          onClick={openParentModal}
          className="outline-button parent-button"
          disabled={loading}
        >
          Link account
        </button>
      </div>

      {isParentModalOpen && (
        <div className="modal-overlay">
          <div className="modal-content">
            <h3 className="modal-title">See your child&apos;s progress</h3>
            <p className="modal-description">
              Enter your child&apos;s learning key to view their progress and recent work.
            </p>

            <form onSubmit={handleLearningKeySubmit}>
              <div className="form-group">
                <label htmlFor="learningKey" className="form-label">
                  Learning key
                </label>
                <input
                  type="text"
                  id="learningKey"
                  className="form-input"
                  value={learningKey}
                  onChange={(e) => {
                    setLearningKey(e.target.value);
                    setKeyError('');
                  }}
                  placeholder="e.g. mRs74jHrK6t2gJHFB"
                  autoFocus
                />
                {keyError && (
                  <div className="error-message small-error">{keyError}</div>
                )}
              </div>

              <div className="modal-actions">
                <button type="submit" className="auth-button primary-button">
                  Link account
                </button>
                <button
                  type="button"
                  onClick={closeModal}
                  className="secondary-button"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default LoginForm;
