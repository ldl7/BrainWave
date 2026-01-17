import React, { useState, useEffect } from 'react';
import { useAuth } from './AuthContext';
import { API_ENDPOINTS } from './config/api';

// Subject configuration matching ChildProgressDashboard
const SUBJECT_CONFIG = {
  algebra: { s: "Algebra", c: "#FF9800" },
  advanced_math: { s: "Advanced Math", c: "#9C27B0" },
  problem_solving: { s: "Problem Solving", c: "#00BCD4" },
  geometry: { s: "Geometry & Trig", c: "#E91E63" },
  reading_writing: { s: "Reading & Writing", c: "#1DA1F2" },
  craft_structure: { s: "Craft & Structure", c: "#4CAF50" },
};

// Animated circle that fills as the number counts up
function AnimatedCircle({ subject, isDarkMode }) {
  const [currentProgress, setCurrentProgress] = useState(0);
  
  useEffect(() => {
    if (currentProgress >= subject.p) return;
    const t = setTimeout(() => setCurrentProgress(c => Math.min(c + 1, subject.p)), 25);
    return () => clearTimeout(t);
  }, [currentProgress, subject.p]);

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
      <div
        style={{
          flexShrink: 0,
          width: 50,
          height: 50,
          borderRadius: "50%",
          background: `conic-gradient(${subject.c} ${currentProgress}%, ${isDarkMode ? '#34495e' : '#eee'} ${currentProgress}%)`,
          padding: 4,
          transition: "background 0.1s ease",
        }}
      >
        <div
          style={{
            width: "100%",
            height: "100%",
            background: isDarkMode ? "#2c3e50" : "#fff",
            borderRadius: "50%",
            display: "grid",
            placeItems: "center",
            fontWeight: "bold",
            fontSize: "10px",
            color: subject.c,
          }}
        >
          {currentProgress}%
        </div>
      </div>
      <span style={{ fontSize: "9px", color: isDarkMode ? "#bdc3c7" : "#666", textAlign: "center", maxWidth: 60 }}>
        {subject.s}
      </span>
    </div>
  );
}

export default function TinyCircles() {
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [subjects, setSubjects] = useState([]);
  const { getAuthHeaders } = useAuth();

  // Fetch progress data from API
  useEffect(() => {
    const fetchProgress = async () => {
      try {
        const response = await fetch(API_ENDPOINTS.USER.PROFILE, {
          headers: {
            'Content-Type': 'application/json',
            ...getAuthHeaders()
          }
        });

        if (response.ok) {
          const data = await response.json();
          const subjectData = [];

          // Handle subject_progress object from API
          if (data.subject_progress && typeof data.subject_progress === 'object') {
            Object.entries(data.subject_progress).forEach(([category, progress]) => {
              const config = SUBJECT_CONFIG[category];
              if (config) {
                subjectData.push({
                  s: config.s,
                  p: Math.round(progress.percentage) || 0,
                  c: config.c
                });
              }
            });
          }

          // Add missing subjects with 0%
          Object.entries(SUBJECT_CONFIG).forEach(([key, config]) => {
            const exists = subjectData.find(s => s.s === config.s);
            if (!exists) {
              subjectData.push({ s: config.s, p: 0, c: config.c });
            }
          });

          setSubjects(subjectData);
        } else {
          // Default to 0% for all subjects on error
          const defaultSubjects = Object.values(SUBJECT_CONFIG).map(config => ({
            s: config.s, p: 0, c: config.c
          }));
          setSubjects(defaultSubjects);
        }
      } catch (err) {
        // Default to 0% for all subjects on error
        const defaultSubjects = Object.values(SUBJECT_CONFIG).map(config => ({
          s: config.s, p: 0, c: config.c
        }));
        setSubjects(defaultSubjects);
      }
    };

    fetchProgress();
  }, [getAuthHeaders]);

  // Check dark mode
  useEffect(() => {
    const checkDarkMode = () => {
      const app = document.querySelector('.app');
      setIsDarkMode(app?.classList.contains('dark-mode') || false);
    };
    
    checkDarkMode();
    const observer = new MutationObserver(checkDarkMode);
    const app = document.querySelector('.app');
    if (app) {
      observer.observe(app, { attributes: true, attributeFilter: ['class'] });
    }
    
    return () => observer.disconnect();
  }, []);

  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(3, 1fr)",
        gap: "12px",
        background: isDarkMode ? "#2c3e50" : "#f9f9f9",
        padding: "12px",
      }}
    >
      {subjects.map((s, i) => (
        <AnimatedCircle key={i} subject={s} isDarkMode={isDarkMode} />
      ))}
    </div>
  );
}