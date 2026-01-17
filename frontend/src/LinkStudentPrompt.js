import React, { useState } from 'react';
import { useAuth } from './AuthContext';
import { API_ENDPOINTS } from './config/api';
import './LinkStudentPrompt.css';

const LinkStudentPrompt = ({ onComplete, onSkip }) => {
  const { getAuthHeaders } = useAuth();
  const [studentCode, setStudentCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [linkedStudents, setLinkedStudents] = useState([]);

  const handleLinkStudent = async (e) => {
    e.preventDefault();
    if (!studentCode.trim()) return;

    setLoading(true);
    setError('');

    try {
      const response = await fetch(API_ENDPOINTS.PARENT.LINK_STUDENT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify({ student_code: studentCode.trim() })
      });

      const data = await response.json();

      if (response.ok) {
        setLinkedStudents([...linkedStudents, data.student_username]);
        setStudentCode('');
      } else {
        setError(data.error || 'Failed to link student');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="link-student-prompt">
      <div className="prompt-card">
        <div className="prompt-header">
          <h1>Welcome, Parent!</h1>
          <p>Link your child's account to view their progress</p>
        </div>

        {linkedStudents.length > 0 && (
          <div className="linked-students">
            <h3>Linked Students:</h3>
            <ul>
              {linkedStudents.map((name, index) => (
                <li key={index}>✓ {name}</li>
              ))}
            </ul>
          </div>
        )}

        <form onSubmit={handleLinkStudent} className="link-form">
          <div className="input-group">
            <label>Student Code</label>
            <input
              type="text"
              value={studentCode}
              onChange={(e) => setStudentCode(e.target.value)}
              placeholder="Enter code (e.g., iWUuwWotkjZ3)"
              maxLength={12}
              disabled={loading}
            />
            <small>Ask your child for their student code from their profile</small>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" className="link-btn" disabled={loading || !studentCode.trim()}>
            {loading ? 'Linking...' : 'Link Student'}
          </button>
        </form>

        <div className="prompt-actions">
          {linkedStudents.length > 0 ? (
            <button className="continue-btn" onClick={onComplete}>
              Continue to Dashboard →
            </button>
          ) : (
            <button className="skip-btn" onClick={onSkip}>
              Skip for now
            </button>
          )}
        </div>

        <p className="help-text">
          You can always add more students later from your dashboard.
        </p>
      </div>
    </div>
  );
};

export default LinkStudentPrompt;
