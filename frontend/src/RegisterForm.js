import React, { useState } from 'react';
import { useAuth } from './AuthContext';
import './LoginForm.css';

const RegisterForm = ({ onSwitchToLogin }) => {
  const [step, setStep] = useState('role'); // 'role' or 'details'
  const [userType, setUserType] = useState('');
  const [username, setUsername] = useState('');
  const [email,    setEmail]    = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  const [error,   setError]   = useState('');
  const [loading, setLoading] = useState(false);

  const { register } = useAuth();

  const handleRoleSelect = (role) => {
    setUserType(role);
    setStep('details');
  };

  const handleBackToRole = () => {
    setStep('role');
    setError('');
  };

  const validateForm = () => {
    if (username.trim().length < 3) {
      setError('Username must be at least 3 characters long');
      return false;
    }

    if (!email.includes('@')) {
      setError('Please enter a valid email address');
      return false;
    }

    if (password.length < 8) {
      setError('Password must be at least 8 characters long');
      return false;
    }

    if (!/(?=.*[a-zA-Z])(?=.*\d)/.test(password)) {
      setError('Password must contain both letters and numbers');
      return false;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return false;
    }

    return true;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!validateForm()) return;

    setLoading(true);

    const result = await register(username, email, password, userType);
    
    if (!result.success) {
      setError(result.error);
    }

    setLoading(false);
  };

  // Role Selection Screen
  if (step === 'role') {
    return (
      <div className="auth-form">
        <h2>Join Brain Wave</h2>
        <p className="role-subtitle">Select your account type</p>
        
        <div className="role-selection">
          <button 
            type="button"
            className="role-card student-card"
            onClick={() => handleRoleSelect('student')}
          >
            <div className="role-icon">📚</div>
            <h3>I'm a Student</h3>
            <p>Practice tests, get help with homework, and track your progress</p>
          </button>
          
          <button 
            type="button"
            className="role-card parent-card"
            onClick={() => handleRoleSelect('parent')}
          >
            <div className="role-icon">👨‍👩‍👧</div>
            <h3>I'm a Parent</h3>
            <p>Monitor your child's progress and see their learning journey</p>
          </button>
        </div>
        
        <p className="auth-switch">
          Already have an account?{' '}
          <button 
            type="button" 
            onClick={onSwitchToLogin}
            className="link-button"
          >
            Login here
          </button>
        </p>
      </div>
    );
  }

  // Registration Details Form
  return (
    <div className="auth-form">
      <button type="button" className="back-to-role" onClick={handleBackToRole}>
        ← Back
      </button>
      <div className="auth-header">
        <h2 className="auth-title">Register as {userType === 'parent' ? 'Parent' : 'Student'}</h2>
      </div>

      <form onSubmit={handleSubmit} className="auth-form-body">
        <div className="form-group">
          <label htmlFor="username" className="form-label">
            Username
          </label>
          <input
            type="text"
            id="username"
            className="form-input"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Choose a username"
            required
            disabled={loading}
            minLength={3}
          />
        </div>

        <div className="form-group">
          <label htmlFor="email" className="form-label">
            Email
          </label>
          <input
            type="email"
            id="email"
            className="form-input"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            required
            disabled={loading}
          />
        </div>

        <div className="form-row-2">
  <div className="form-group">
    <label htmlFor="password" className="form-label">Password</label>
    <input
      type="password"
      id="password"
      className="form-input"
      value={password}
      onChange={(e) => setPassword(e.target.value)}
      placeholder="Password"
      required
      disabled={loading}
    />
  </div>
  
  <div className="form-group">
    <label htmlFor="confirmPassword" className="form-label">Confirm</label>
    <input
      type="password"
      id="confirmPassword"
      className="form-input"
      value={confirmPassword}
      onChange={(e) => setConfirmPassword(e.target.value)}
      placeholder="Confirm"
      required
      disabled={loading}
    />
  </div>
</div>


        {error && <div className="error-message">{error}</div>}

        <button
          type="submit"
          disabled={loading}
          className="auth-button primary-button"
        >
          {loading ? 'Creating account…' : 'Create account'}
        </button>
      </form>

      <div className="auth-meta-row">
        <p className="auth-switch">
          Already have an account?{' '}
          <button
            type="button"
            onClick={onSwitchToLogin}
            className="link-button"
            disabled={loading}
          >
            Sign in
          </button>
        </p>
      </div>
    </div>
  );
};

export default RegisterForm;
