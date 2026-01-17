import React, { useState, useEffect } from "react";
import "./ChildProgressDashboard.css";
import { useAuth } from "./AuthContext";
import { API_ENDPOINTS } from "./config/api";

// Subject configuration with display names and colors
const SUBJECT_CONFIG = {
  algebra: { s: "Algebra", c: "#FF9800" },
  advanced_math: { s: "Advanced Math", c: "#9C27B0" },
  problem_solving: { s: "Problem Solving & Data Analysis", c: "#00BCD4" },
  geometry: { s: "Geometry & Trigonometry", c: "#E91E63" },
  reading_writing: { s: "Reading & Writing", c: "#1DA1F2" },
  craft_structure: { s: "Craft & Structure", c: "#4CAF50" },
};

// Hook that returns animated value from 0 to target
function useAnimatedValue(to, duration = 1200, start = false) {
  const [value, setValue] = useState(0);

  useEffect(() => {
    if (!start) return;
    
    let frame;
    const startTime = performance.now();

    const tick = (now) => {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const nextValue = Math.round(progress * to);
      setValue(nextValue);
      if (progress < 1) {
        frame = requestAnimationFrame(tick);
      }
    };

    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [to, duration, start]);

  return value;
}

// Get performance message based on percentage
function getPerformanceMessage(percentage) {
  if (percentage >= 90) return "Doing great in this subject! 🌟";
  if (percentage >= 80) return "Strong understanding, working on up! 💪";
  if (percentage >= 70) return "Needs work 📚";
  return "Should be a priority ⚠️";
}

// Subject card with animated gauge that fills as number ticks up
function SubjectCard({ subject, index, visible, onPractice }) {
  const animatedValue = useAnimatedValue(subject.p, 1200, visible);
  
  return (
    <article
      className={`subject-card ${visible ? "subject-card--visible" : ""}`}
      style={{ transitionDelay: `${index * 80}ms` }}
    >
      <div className="subject-ring">
        <div
          className="subject-ring__outer"
          style={{
            background: `conic-gradient(${subject.c} ${animatedValue}%, #eee 0%)`,
          }}
        >
          <div className="subject-ring__inner">
            <span style={{ color: subject.c }}>
              {animatedValue}%
            </span>
          </div>
        </div>
      </div>

      <div className="subject-text">
        <div className="subject-name">{subject.s}</div>
        <div className="subject-subline">{getPerformanceMessage(subject.p)}</div>
      </div>

      <button 
        className="practice-btn"
        onClick={() => onPractice(subject.category)}
        style={{ backgroundColor: subject.c }}
      >
        Practice
      </button>
    </article>
  );
}

export default function ChildProgressDashboard({ onBack, onPractice }) {
  const [visible, setVisible] = useState(false);
  const [subjects, setSubjects] = useState([]);
  const [overallAvg, setOverallAvg] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { user, getAuthHeaders } = useAuth();

  useEffect(() => {
    const fetchProgress = async () => {
      try {
        setLoading(true);
        // Use /user/profile endpoint which includes subject_progress from SAT tests
        const response = await fetch(API_ENDPOINTS.USER.PROFILE, {
          headers: {
            'Content-Type': 'application/json',
            ...getAuthHeaders()
          }
        });

        if (response.ok) {
          const data = await response.json();
          
          // Transform API data to display format
          const subjectData = [];
          
          // Handle subject_progress object from API (keyed by category)
          if (data.subject_progress && typeof data.subject_progress === 'object') {
            Object.entries(data.subject_progress).forEach(([category, progress]) => {
              const config = SUBJECT_CONFIG[category];
              if (config) {
                subjectData.push({
                  s: config.s,
                  p: progress.percentage || 0,
                  c: config.c,
                  category: category,
                  attempted: progress.total_attempted || 0,
                  correct: progress.total_correct || 0
                });
              }
            });
          }
          
          // Add missing subjects with 0% (subjects user hasn't attempted yet)
          Object.entries(SUBJECT_CONFIG).forEach(([key, config]) => {
            const exists = subjectData.find(s => s.s === config.s);
            if (!exists) {
              subjectData.push({
                s: config.s,
                p: 0,
                c: config.c,
                category: key,
                attempted: 0,
                correct: 0
              });
            }
          });
          
          setSubjects(subjectData);
          
          // Use overall_percentage from API if available, otherwise calculate
          if (data.overall_percentage !== undefined) {
            setOverallAvg(Math.round(data.overall_percentage));
          } else if (subjectData.length > 0) {
            const avg = Math.round(
              subjectData.reduce((acc, x) => acc + x.p, 0) / subjectData.length
            );
            setOverallAvg(avg);
          }
          
          setError(null);
        } else {
          console.error('Failed to fetch progress:', response.status);
          setError('Failed to load progress data');
          // Show default subjects on error
          const defaultSubjects = Object.entries(SUBJECT_CONFIG).map(([key, config]) => ({
            s: config.s,
            p: 0,
            c: config.c,
            category: key,
            attempted: 0,
            correct: 0
          }));
          setSubjects(defaultSubjects);
        }
      } catch (err) {
        console.error('Error fetching progress:', err);
        setError('Failed to connect to server');
        // Show default subjects on error
        const defaultSubjects = Object.entries(SUBJECT_CONFIG).map(([key, config]) => ({
          s: config.s,
          p: 0,
          c: config.c,
          category: key,
          attempted: 0,
          correct: 0
        }));
        setSubjects(defaultSubjects);
      } finally {
        setLoading(false);
      }
    };

    fetchProgress();
  }, [getAuthHeaders]);

  useEffect(() => {
    if (!loading) {
      const t = setTimeout(() => setVisible(true), 50);
      return () => clearTimeout(t);
    }
  }, [loading]);

  if (loading) {
    return (
      <div className="progress-page">
        <header className="progress-header">
          <button className="progress-back" onClick={onBack}>
            ← Back
          </button>
          <div>
            <h2>Loading Progress...</h2>
            <p>Please wait while we fetch your data.</p>
          </div>
        </header>
        <div className="progress-loading">
          <div className="loading-spinner"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="progress-page">
      <header className="progress-header">
        <button className="progress-back" onClick={onBack}>
          ← Back
        </button>
        <div>
          <h2>{user?.username}'s Progress</h2>
          <p>Overview of recent learning performance by subject.</p>
        </div>
      </header>

      {error && (
        <div className="progress-error">
          <p>⚠️ {error}</p>
        </div>
      )}

      <section className="progress-summary-row">
        <div className="summary-chip">
          <span className="summary-label">Overall Avg</span>
          <span className="summary-value">{overallAvg}%</span>
        </div>
        <div className="summary-chip subtle">
          <span className="summary-label">Last updated</span>
          <span className="summary-value">Today</span>
        </div>
      </section>

      <section className="subject-grid">
        {subjects.map((x, i) => (
          <SubjectCard key={x.s} subject={x} index={i} visible={visible} onPractice={onPractice} />
        ))}
      </section>

      <footer className="progress-footer">
        Updates daily · Brain Wave
      </footer>
    </div>
  );
}
