/**
 * Subject Constants
 * Canonical definitions for all subjects/categories used throughout the application.
 * This ensures consistency between frontend display and backend data keys.
 */

// SAT Subject Categories with their display names and colors
export const SAT_SUBJECTS = [
  { 
    key: 'algebra', 
    displayName: 'Algebra', 
    color: '#FF9800',
    subjectArea: 'math'
  },
  { 
    key: 'advanced_math', 
    displayName: 'Advanced Math', 
    color: '#9C27B0',
    subjectArea: 'math'
  },
  { 
    key: 'problem_solving', 
    displayName: 'Problem Solving & Data Analysis', 
    color: '#00BCD4',
    subjectArea: 'math'
  },
  { 
    key: 'geometry', 
    displayName: 'Geometry & Trigonometry', 
    color: '#E91E63',
    subjectArea: 'math'
  },
  { 
    key: 'reading_writing', 
    displayName: 'Reading & Writing', 
    color: '#1DA1F2',
    subjectArea: 'reading_writing'
  },
  { 
    key: 'craft_structure', 
    displayName: 'Craft & Structure', 
    color: '#4CAF50',
    subjectArea: 'reading_writing'
  },
];

// Tutor mode options for the chat interface
export const TUTOR_MODES = [
  { value: 'default', label: 'General' },
  { value: 'reading_writing', label: 'Reading & Writing' },
  { value: 'math', label: 'Math' },
  { value: 'algebra', label: 'Algebra' },
  { value: 'advanced_math', label: 'Advanced Math' },
  { value: 'problem_solving', label: 'Problem Solving' },
  { value: 'geometry', label: 'Geometry & Trig' },
  { value: 'science', label: 'Science' },
  { value: 'biology', label: 'Biology' },
  { value: 'chemistry', label: 'Chemistry' },
  { value: 'physics', label: 'Physics' },
];

/**
 * Get display name for a category key
 * @param {string} key - The category key from the backend
 * @returns {string} - The human-readable display name
 */
export const getCategoryDisplayName = (key) => {
  const subject = SAT_SUBJECTS.find(s => s.key === key);
  if (subject) return subject.displayName;
  
  // Fallback: convert snake_case to Title Case
  return key
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
};

/**
 * Get color for a category key
 * @param {string} key - The category key
 * @returns {string} - The hex color code
 */
export const getCategoryColor = (key) => {
  const subject = SAT_SUBJECTS.find(s => s.key === key);
  return subject?.color || '#757575';
};

/**
 * Get performance message based on percentage score
 * @param {number} percentage - Score percentage (0-100)
 * @returns {string} - Encouragement message with emoji
 */
export const getPerformanceMessage = (percentage) => {
  if (percentage >= 90) return 'Doing great! 🌟';
  if (percentage >= 80) return 'Strong progress! 💪';
  if (percentage >= 70) return 'Needs work 📚';
  if (percentage === 0) return 'Not started yet';
  return 'Should be a priority ⚠️';
};

export default SAT_SUBJECTS;
