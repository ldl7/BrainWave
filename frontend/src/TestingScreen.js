import React, { useState, useEffect } from 'react';
import { useAuth } from './AuthContext';
import { API_ENDPOINTS } from './config/api';
import './TestingScreen.css';

const TestingScreen = ({ onBack, initialCategory = null, practiceMode = false }) => {
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [showResult, setShowResult] = useState(false);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [testComplete, setTestComplete] = useState(false);
  const [score, setScore] = useState({ correct: 0, total: 0 });
  const [isPracticeMode, setIsPracticeMode] = useState(practiceMode);
  const { getAuthHeaders } = useAuth();

  useEffect(() => {
    if (initialCategory && practiceMode) {
      // If coming from Practice button, load practice questions directly
      loadPracticeQuestions(initialCategory);
    } else {
      loadCategories();
    }
  }, [initialCategory, practiceMode]);

  const loadCategories = async () => {
    try {
      const response = await fetch(API_ENDPOINTS.TEST.CATEGORIES, {
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        }
      });
      if (response.ok) {
        const data = await response.json();
        setCategories(data.categories);
      }
    } catch (error) {
      console.error('Failed to load categories:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadPracticeQuestions = async (categoryId) => {
    setLoading(true);
    setIsPracticeMode(true);
    try {
      const response = await fetch(API_ENDPOINTS.TEST.PRACTICE(categoryId), {
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        }
      });
      if (response.ok) {
        const data = await response.json();
        setSelectedCategory({ id: categoryId, name: data.category_name });
        setQuestions(data.questions);
        setCurrentQuestionIndex(0);
        setScore({ correct: 0, total: 0 });
        setTestComplete(false);
      }
    } catch (error) {
      console.error('Failed to load practice questions:', error);
    } finally {
      setLoading(false);
    }
  };

  const selectCategory = async (category) => {
    setLoading(true);
    setSelectedCategory(category);
    try {
      const response = await fetch(API_ENDPOINTS.TEST.QUESTIONS(category.id), {
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        }
      });
      if (response.ok) {
        const data = await response.json();
        setQuestions(data.questions);
        setCurrentQuestionIndex(0);
        setScore({ correct: 0, total: 0 });
        setTestComplete(false);
      }
    } catch (error) {
      console.error('Failed to load questions:', error);
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async () => {
    if (!selectedAnswer) return;

    const currentQuestion = questions[currentQuestionIndex];
    
    try {
      const response = await fetch(API_ENDPOINTS.TEST.SUBMIT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify({
          question_id: currentQuestion.id,
          category: selectedCategory.id,
          selected_answer: selectedAnswer
        })
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
        setShowResult(true);
        setScore(prev => ({
          correct: prev.correct + (data.is_correct ? 1 : 0),
          total: prev.total + 1
        }));
      }
    } catch (error) {
      console.error('Failed to submit answer:', error);
    }
  };

  const nextQuestion = () => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(prev => prev + 1);
      setSelectedAnswer(null);
      setShowResult(false);
      setResult(null);
    } else {
      setTestComplete(true);
    }
  };

  const resetTest = () => {
    setSelectedCategory(null);
    setQuestions([]);
    setCurrentQuestionIndex(0);
    setSelectedAnswer(null);
    setShowResult(false);
    setResult(null);
    setTestComplete(false);
    setScore({ correct: 0, total: 0 });
  };

  if (loading) {
    return (
      <div className="testing-screen">
        <div className="testing-header">
          <button className="back-btn" onClick={onBack}>← Back</button>
          <h1>SAT Practice Tests</h1>
        </div>
        <div className="loading">Loading...</div>
      </div>
    );
  }

  // Category Selection Screen
  if (!selectedCategory) {
    return (
      <div className="testing-screen">
        <div className="testing-header">
          <button className="back-btn" onClick={onBack}>← Back</button>
          <h1>SAT Practice Tests</h1>
        </div>
        <div className="category-grid">
          {categories.map(cat => (
            <div 
              key={cat.id} 
              className={`category-card ${cat.subject_area}`}
              onClick={() => selectCategory(cat)}
            >
              <h3>{cat.name}</h3>
              <p>{cat.question_count} questions</p>
              <span className="subject-badge">{cat.subject_area}</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // Test Complete Screen
  if (testComplete) {
    const percentage = Math.round((score.correct / score.total) * 100);
    return (
      <div className="testing-screen">
        <div className="testing-header">
          <button className="back-btn" onClick={resetTest}>← Categories</button>
          <h1>Test Complete!</h1>
        </div>
        <div className="test-complete">
          <div className="score-circle">
            <span className="score-number">{percentage}%</span>
          </div>
          <h2>Your Score: {score.correct} / {score.total}</h2>
          <p className="score-message">
            {percentage >= 80 ? "Excellent work! Keep it up!" :
             percentage >= 60 ? "Good job! Keep practicing!" :
             "Keep studying! You'll improve with practice!"}
          </p>
          <div className="complete-actions">
            <button className="retry-btn" onClick={() => selectCategory(selectedCategory)}>
              Try Again
            </button>
            <button className="categories-btn" onClick={resetTest}>
              Choose Another Category
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Question Screen
  const currentQuestion = questions[currentQuestionIndex];

  return (
    <div className="testing-screen">
      <div className="testing-header">
        <button className="back-btn" onClick={resetTest}>← Categories</button>
        <h1>{selectedCategory.name}</h1>
        <div className="progress-indicator">
          Question {currentQuestionIndex + 1} of {questions.length}
        </div>
      </div>

      <div className="question-container">
        <div className="question-progress-bar">
          <div 
            className="progress-fill" 
            style={{ width: `${((currentQuestionIndex + 1) / questions.length) * 100}%` }}
          />
        </div>

        <div className="question-card">
          <p className="question-text">{currentQuestion.question}</p>
          
          <div className="options-list">
            {currentQuestion.options.map((option, index) => (
              <button
                key={index}
                className={`option-btn ${selectedAnswer === option ? 'selected' : ''} 
                  ${showResult && option.startsWith(result?.correct_answer) ? 'correct' : ''}
                  ${showResult && selectedAnswer === option && !result?.is_correct ? 'incorrect' : ''}`}
                onClick={() => !showResult && setSelectedAnswer(option)}
                disabled={showResult}
              >
                {option}
              </button>
            ))}
          </div>

          {showResult && (
            <div className={`result-feedback ${result.is_correct ? 'correct' : 'incorrect'}`}>
              <h3>{result.is_correct ? '✓ Correct!' : '✗ Incorrect'}</h3>
              <p className="explanation">{result.explanation}</p>
            </div>
          )}

          <div className="question-actions">
            {!showResult ? (
              <button 
                className="submit-btn" 
                onClick={submitAnswer}
                disabled={!selectedAnswer}
              >
                Submit Answer
              </button>
            ) : (
              <button className="next-btn" onClick={nextQuestion}>
                {currentQuestionIndex < questions.length - 1 ? 'Next Question →' : 'See Results'}
              </button>
            )}
          </div>
        </div>

        <div className="score-tracker">
          Score: {score.correct} / {score.total}
        </div>
      </div>
    </div>
  );
};

export default TestingScreen;
