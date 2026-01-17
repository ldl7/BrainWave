import React, { useState, useEffect } from 'react';
import { useAuth } from './AuthContext';
import { API_ENDPOINTS } from './config/api';
import { SAT_SUBJECTS, getCategoryDisplayName, getCategoryColor, getPerformanceMessage } from './config/subjects';
import './ParentDashboard.css';

// All SAT subjects with colors and placeholder data (same as ChildProgressDashboard)
// Use shared subject constants - map to expected format for backward compatibility
const ALL_SUBJECTS = SAT_SUBJECTS.map(s => ({
  key: s.displayName,
  name: s.displayName,
  color: s.color,
  placeholder: 0
}));

// Hook for animated value
function useAnimatedValue(to, duration = 1200, start = false) {
  const [value, setValue] = useState(0);

  useEffect(() => {
    if (!start) return;
    let frame;
    const startTime = performance.now();

    const tick = (now) => {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      setValue(Math.round(progress * to));
      if (progress < 1) {
        frame = requestAnimationFrame(tick);
      }
    };

    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [to, duration, start]);

  return value;
}

// Subject gauge card component
function SubjectGauge({ subject, percentage, index, visible }) {
  const animatedValue = useAnimatedValue(percentage, 1200, visible);
  
  return (
    <div
      className={`subject-gauge-card ${visible ? "subject-gauge-card--visible" : ""}`}
      style={{ transitionDelay: `${index * 80}ms` }}
    >
      <div className="gauge-ring">
        <div
          className="gauge-ring__outer"
          style={{
            background: `conic-gradient(${subject.color} ${animatedValue}%, #eee 0%)`,
          }}
        >
          <div className="gauge-ring__inner">
            <span style={{ color: subject.color }}>
              {animatedValue}%
            </span>
          </div>
        </div>
      </div>
      <div className="gauge-text">
        <div className="gauge-name">{subject.name}</div>
        <div className="gauge-subline">{getPerformanceMessage(percentage)}</div>
      </div>
    </div>
  );
}

const ParentDashboard = ({ onBack }) => {
  const { getAuthHeaders } = useAuth();
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [studentCode, setStudentCode] = useState('');
  const [linkingStudent, setLinkingStudent] = useState(false);
  const [showAddStudent, setShowAddStudent] = useState(false);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    fetchStudents();
    const t = setTimeout(() => setVisible(true), 100);
    return () => clearTimeout(t);
  }, []);

  const fetchStudents = async () => {
    try {
      const response = await fetch(API_ENDPOINTS.PARENT.STUDENTS, {
        headers: getAuthHeaders()
      });
      
      if (response.ok) {
        const data = await response.json();
        // Fetch detailed progress for each student
        const studentsWithProgress = await Promise.all(
          data.students.map(async (student) => {
            const progressResponse = await fetch(
              API_ENDPOINTS.PARENT.STUDENT_PROGRESS(student.student_id),
              { headers: getAuthHeaders() }
            );
            if (progressResponse.ok) {
              const progressData = await progressResponse.json();
              return { ...student, ...progressData };
            }
            return student;
          })
        );
        setStudents(studentsWithProgress);
      } else {
        setError('Failed to load students');
      }
    } catch (err) {
      setError('Network error');
    } finally {
      setLoading(false);
    }
  };

  const handleLinkStudent = async (e) => {
    e.preventDefault();
    if (!studentCode.trim()) return;

    setLinkingStudent(true);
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
        setStudentCode('');
        setShowAddStudent(false);
        fetchStudents();
      } else {
        setError(data.error || 'Failed to link student');
      }
    } catch (err) {
      setError('Network error');
    } finally {
      setLinkingStudent(false);
    }
  };

  const handleUnlinkStudent = async (studentId) => {
    if (!window.confirm('Are you sure you want to unlink this student?')) return;

    try {
      const response = await fetch(API_ENDPOINTS.PARENT.UNLINK_STUDENT(studentId), {
        method: 'DELETE',
        headers: getAuthHeaders()
      });

      if (response.ok) {
        fetchStudents();
      } else {
        setError('Failed to unlink student');
      }
    } catch (err) {
      setError('Network error');
    }
  };

  // Helper to get subject data - use real data if available, otherwise use placeholder
  const getSubjectPercentage = (student, subject) => {
    if (student.subject_progress && student.subject_progress[subject.key]) {
      return student.subject_progress[subject.key].percentage || subject.placeholder;
    }
    // Use placeholder data when no real data exists
    return subject.placeholder;
  };

  if (loading) {
    return (
      <div className="parent-dashboard">
        <div className="loading">Loading students...</div>
      </div>
    );
  }

  return (
    <div className="parent-dashboard">
      <header className="dashboard-header">
        <button className="back-btn" onClick={onBack}>← Back</button>
        <div className="header-title">
          <h1>Parent Dashboard</h1>
          <p>Monitor your children's learning progress</p>
        </div>
        <button 
          className="add-student-btn"
          onClick={() => setShowAddStudent(!showAddStudent)}
        >
          {showAddStudent ? '✕ Cancel' : '+ Add Student'}
        </button>
      </header>

      {error && <div className="error-banner">{error}</div>}

      {/* Add Student Modal */}
      {showAddStudent && (
        <div className="add-student-modal">
          <div className="modal-content">
            <h3>Link a Student</h3>
            <p>Enter your child's student code to view their progress</p>
            <form onSubmit={handleLinkStudent}>
              <input
                type="text"
                value={studentCode}
                onChange={(e) => setStudentCode(e.target.value)}
                placeholder="Enter Student Code (e.g., KKjwCiAtaPZQ)"
                maxLength={12}
                disabled={linkingStudent}
                autoFocus
              />
              <div className="modal-actions">
                <button type="submit" className="link-btn" disabled={linkingStudent || !studentCode.trim()}>
                  {linkingStudent ? 'Linking...' : 'Link Student'}
                </button>
                <button type="button" className="cancel-btn" onClick={() => setShowAddStudent(false)}>
                  Cancel
                </button>
              </div>
            </form>
            <p className="hint">Students can find their code in their profile settings.</p>
          </div>
        </div>
      )}

      {/* Main Content Area - Student Cards */}
      <div className="students-content">
        {students.length === 0 ? (
          <div className="no-students">
            <div className="empty-state">
              <span className="empty-icon">👨‍👩‍👧‍👦</span>
              <h2>No Students Linked</h2>
              <p>Click "Add Student" and enter your child's student code to get started.</p>
              <button className="add-first-btn" onClick={() => setShowAddStudent(true)}>
                + Add Your First Student
              </button>
            </div>
          </div>
        ) : (
          <div className="student-cards-container">
            {students.map((student) => (
              <div key={student.student_id} className="student-floating-card">
                <div className="card-header">
                  <div className="student-info">
                    <span className="student-avatar">{student.username.charAt(0).toUpperCase()}</span>
                    <div>
                      <h2>{student.username}'s Progress</h2>
                      <p>Overview of learning performance by subject</p>
                    </div>
                  </div>
                  <button 
                    className="unlink-btn"
                    onClick={() => handleUnlinkStudent(student.student_id)}
                    title="Unlink student"
                  >
                    ×
                  </button>
                </div>

                {/* Summary Row */}
                <div className="summary-row">
                  <div className="summary-chip primary">
                    <span className="summary-label">Overall Avg</span>
                    <span className="summary-value">{student.overall_percentage || 0}%</span>
                  </div>
                  <div className="summary-chip">
                    <span className="summary-label">Questions</span>
                    <span className="summary-value">{student.total_correct || 0}/{student.total_attempted || 0}</span>
                  </div>
                  <div className="summary-chip subtle">
                    <span className="summary-label">Last updated</span>
                    <span className="summary-value">Today</span>
                  </div>
                </div>

                {/* Subject Gauges Grid */}
                <div className="subject-gauges-grid">
                  {ALL_SUBJECTS.map((subject, index) => (
                    <SubjectGauge
                      key={subject.key}
                      subject={subject}
                      percentage={getSubjectPercentage(student, subject)}
                      index={index}
                      visible={visible}
                    />
                  ))}
                </div>

                {/* Areas to Improve */}
                {student.wrong_answers_by_category && Object.keys(student.wrong_answers_by_category).length > 0 && (
                  <div className="areas-to-improve">
                    <h3>Areas to Focus On</h3>
                    <div className="improvement-tags">
                      {Object.entries(student.wrong_answers_by_category).map(([category, count]) => (
                        <span key={category} className="improvement-tag">
                          {category}: {count} to review
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                <div className="card-footer">
                  Updates daily · Brain Wave
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ParentDashboard;
