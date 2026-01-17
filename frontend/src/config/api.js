/**
 * API Configuration
 * Centralized API URL configuration for the BrainWave frontend.
 * Uses environment variables in production, falls back to localhost for development.
 */

// API Base URL - uses environment variable if available, otherwise defaults to localhost
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://127.0.0.1:5000';

/**
 * API Endpoints
 * All backend endpoints are defined here for consistency and easy maintenance.
 */
export const API_ENDPOINTS = {
  // Authentication
  AUTH: {
    LOGIN: `${API_BASE_URL}/auth/login`,
    REGISTER: `${API_BASE_URL}/auth/register`,
  },
  
  // Chat
  CHAT: {
    SESSIONS: `${API_BASE_URL}/chat/sessions`,
    SESSION: (sessionId) => `${API_BASE_URL}/chat/sessions/${sessionId}`,
    MESSAGES: (sessionId) => `${API_BASE_URL}/chat/sessions/${sessionId}/messages`,
  },
  
  // Tutor
  TUTOR: {
    ASK: `${API_BASE_URL}/tutor/ask`,
  },
  
  // User
  USER: {
    PROFILE: `${API_BASE_URL}/user/profile`,
  },
  
  // Progress
  PROGRESS: {
    STUDENT: `${API_BASE_URL}/progress/student`,
  },
  
  // Testing
  TEST: {
    CATEGORIES: `${API_BASE_URL}/test/categories`,
    QUESTIONS: (categoryId) => `${API_BASE_URL}/test/questions/${categoryId}`,
    PRACTICE: (categoryId) => `${API_BASE_URL}/test/practice/${categoryId}`,
    SUBMIT: `${API_BASE_URL}/test/submit`,
    WRONG_ANSWERS: `${API_BASE_URL}/test/wrong-answers`,
  },
  
  // Parent
  PARENT: {
    STUDENTS: `${API_BASE_URL}/parent/students`,
    LINK_STUDENT: `${API_BASE_URL}/parent/link-student`,
    UNLINK_STUDENT: (studentId) => `${API_BASE_URL}/parent/unlink-student/${studentId}`,
    STUDENT_PROGRESS: (studentId) => `${API_BASE_URL}/parent/student/${studentId}/progress`,
  },
  
  // Health Check
  HEALTH: `${API_BASE_URL}/health`,
};

export default API_BASE_URL;
