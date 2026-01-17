import React, { useState, useRef, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";
import logo from "./bw_logo.png";
import { AuthProvider, useAuth } from './AuthContext';
import { API_ENDPOINTS } from './config/api';
import { TUTOR_MODES } from './config/subjects';
import LoginForm from './LoginForm';
import RegisterForm from './RegisterForm';
import ChatHistory from './ChatHistory';
import ChildProgressDashboard from './ChildProgressDashboard';
import ViewProgress from "./ViewProgress";
import TestingScreen from "./TestingScreen";
import UserProfile from "./UserProfile";
import ParentDashboard from "./ParentDashboard";
import LinkStudentPrompt from "./LinkStudentPrompt";

// Convert LaTeX math symbols to Unicode equivalents
const convertLatexToUnicode = (text) => {
  if (!text) return '';
  return text
    .replace(/\\times/g, '×')
    .replace(/\\div/g, '÷')
    .replace(/\\pm/g, '±')
    .replace(/\\mp/g, '∓')
    .replace(/\\cdot/g, '·')
    .replace(/\\leq/g, '≤')
    .replace(/\\geq/g, '≥')
    .replace(/\\neq/g, '≠')
    .replace(/\\approx/g, '≈')
    .replace(/\\infty/g, '∞')
    .replace(/\\sqrt/g, '√')
    .replace(/\\pi/g, 'π')
    .replace(/\\alpha/g, 'α')
    .replace(/\\beta/g, 'β')
    .replace(/\\gamma/g, 'γ')
    .replace(/\\delta/g, 'δ')
    .replace(/\\theta/g, 'θ')
    .replace(/\\lambda/g, 'λ')
    .replace(/\\sigma/g, 'σ')
    .replace(/\\sum/g, '∑')
    .replace(/\\prod/g, '∏')
    .replace(/\\int/g, '∫')
    .replace(/\\rightarrow/g, '→')
    .replace(/\\leftarrow/g, '←')
    .replace(/\\Rightarrow/g, '⇒')
    .replace(/\\Leftarrow/g, '⇐')
    .replace(/\\forall/g, '∀')
    .replace(/\\exists/g, '∃')
    .replace(/\\in/g, '∈')
    .replace(/\\notin/g, '∉')
    .replace(/\\subset/g, '⊂')
    .replace(/\\supset/g, '⊃')
    .replace(/\\cup/g, '∪')
    .replace(/\\cap/g, '∩')
    .replace(/\\frac\{([^}]*)\}\{([^}]*)\}/g, '($1/$2)')
    .replace(/\^(\d)/g, (_, d) => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d] || `^${d}`)
    .replace(/\^\{(\d+)\}/g, (_, num) => [...num].map(d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d] || d).join(''));
};

// Markdown renderer component
const MarkdownRenderer = ({ content }) => {
  const processedContent = convertLatexToUnicode(content);
  return (
    <ReactMarkdown
      className="markdown-content"
      remarkPlugins={[remarkGfm]}
      components={{
        h1: ({ node, ...props }) => <h1 className="markdown-h1" {...props} />,
        h2: ({ node, ...props }) => <h2 className="markdown-h2" {...props} />,
        h3: ({ node, ...props }) => <h3 className="markdown-h3" {...props} />,
        strong: ({ node, ...props }) => <strong className="markdown-strong" {...props} />,
        em: ({ node, ...props }) => <em className="markdown-em" {...props} />,
        ul: ({ node, ...props }) => <ul className="markdown-ul" {...props} />,
        ol: ({ node, ...props }) => <ol className="markdown-ol" {...props} />,
        li: ({ node, ...props }) => <li className="markdown-li" {...props} />,
        code: ({ node, inline, ...props }) =>
          inline ? <code className="markdown-code-inline" {...props} /> : <code className="markdown-code-block" {...props} />,
        blockquote: ({ node, ...props }) => <blockquote className="markdown-blockquote" {...props} />,
      }}
    >
      {processedContent}
    </ReactMarkdown>
  );
};

// Authentication wrapper component
const AuthScreen = () => {
  const [currentPage, setCurrentPage] = useState('login');
  const [transitionKey, setTransitionKey] = useState(0);

  const goToLogin = () => {
    setCurrentPage('login');
    setTransitionKey((k) => k + 1);
  };

  const goToRegister = () => {
    setCurrentPage('register');
    setTransitionKey((k) => k + 1);
  };

  return (
    <div className="auth-screen">
      <div className="auth-header-fixed">
        <div className="auth-logo">
          <img src={logo} alt="Brain Wave" />
          <div>
            <h1>Brain Wave</h1>
            <p className="auth-tagline">Brain-powered practice, built for your child.</p>
          </div>
        </div>
      </div>

      <div className="auth-container">
        <div className="auth-header-spacer" />
        <div
          key={transitionKey}
          className={`auth-form-transition ${currentPage === 'login' ? 'slide-from-left' : 'slide-from-right'
            }`}
        >
          {currentPage === 'login' && (
            <LoginForm
              onSwitchToRegister={goToRegister}
              onShowProgress={() => setCurrentPage('progress')}
            />
          )}

          {currentPage === 'register' && (
            <RegisterForm onSwitchToLogin={goToLogin} />
          )}

          {currentPage === 'progress' && (
            <ChildProgressDashboard onBack={goToLogin} />
          )}
        </div>
      </div>
    </div>
  );
};



// Main chat application component
const ChatApp = () => {
  const [input, setInput] = useState("");
  const [showProgressDashboard, setShowProgressDashboard] = useState(false);
  const [showTestingScreen, setShowTestingScreen] = useState(false);
  const [showUserProfile, setShowUserProfile] = useState(false);
  const [showParentDashboard, setShowParentDashboard] = useState(false);
  const [showLinkStudentPrompt, setShowLinkStudentPrompt] = useState(false);
  const [practiceCategory, setPracticeCategory] = useState(null);
  const [messages, setMessages] = useState([]);
  const [selectedMode, setSelectedMode] = useState("default");
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [showHistory, setShowHistory] = useState(true);
  const chatBoxRef = useRef(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);
  const fileInputRef = useRef(null);
  const { user, logout, getAuthHeaders } = useAuth();
  const [showUserMenu, setShowUserMenu] = useState(false)
  const [showModeMenu, setShowModeMenu] = useState(false);

  const modeOptions = TUTOR_MODES;

  const currentModeLabel =
    modeOptions.find((m) => m.value === selectedMode)?.label || "General";


  const handleImageSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setSelectedImage(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  // Check if parent needs to link students on first login, otherwise show progress dashboard
  useEffect(() => {
    if (user?.user_type === 'parent' && !user?.has_students) {
      const hasSkippedPrompt = localStorage.getItem('skipped_link_prompt');
      if (!hasSkippedPrompt) {
        setShowLinkStudentPrompt(true);
      } else {
        setShowParentDashboard(true);
      }
    } else if (user) {
      // Default landing page: Progress Dashboard for all users
      setShowProgressDashboard(true);
    }
  }, [user]);

  useEffect(() => {
    const saved = localStorage.getItem('darkMode');
    if (saved) setIsDarkMode(JSON.parse(saved));
  }, []);

  useEffect(() => {
    localStorage.setItem('darkMode', JSON.stringify(isDarkMode));
  }, [isDarkMode]);

  useEffect(() => {
    if (chatBoxRef.current) {
      chatBoxRef.current.scrollTop = chatBoxRef.current.scrollHeight;
    }
  }, [messages]);

  // Load messages when session changes
  useEffect(() => {
    if (currentSessionId) {
      loadSessionMessages(currentSessionId);
    } else {
      setMessages([]);
    }
  }, [currentSessionId]);

  const loadSessionMessages = async (sessionId) => {
    try {
      const response = await fetch(API_ENDPOINTS.CHAT.MESSAGES(sessionId), {
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        }
      });

      if (response.ok) {
        const data = await response.json();
        const formattedMessages = data.messages.map(msg => ({
          role: msg.role,
          content: msg.content,
          image: msg.image,
          mode: msg.role === 'user' ? selectedMode : undefined
        }));
        setMessages(formattedMessages);
      } else {
        console.error('Failed to load messages:', response.status);
        setMessages([]);
      }
    } catch (error) {
      console.error('Failed to load session messages:', error);
      setMessages([]);
    }
  };

  // Detect if user wants to practice wrong answers
  const detectPracticeIntent = (text) => {
    const practicePatterns = [
      /practice.*wrong/i,
      /wrong.*answers/i,
      /mistakes.*made/i,
      /review.*mistakes/i,
      /questions.*got.*wrong/i,
      /missed.*questions/i,
      /practice.*missed/i,
      /help.*with.*mistakes/i,
      /work.*on.*weaknesses/i,
      /improve.*weak/i,
      /struggling.*with/i,
      /problems.*i.*missed/i,
      /what.*did.*i.*get.*wrong/i,
      /incorrect.*answers/i
    ];
    return practicePatterns.some(pattern => pattern.test(text));
  };

  // Fetch wrong answers for context
  const fetchWrongAnswersContext = async () => {
    try {
      const response = await fetch(API_ENDPOINTS.TEST.WRONG_ANSWERS, {
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        }
      });
      if (response.ok) {
        const data = await response.json();
        return data.wrong_answers || [];
      }
    } catch (error) {
      console.error('Failed to fetch wrong answers:', error);
    }
    return [];
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if ((!input.trim() && !selectedImage) || isLoading) return;

    const userMessage = { 
      role: "user", 
      content: input, 
      image: selectedImage,
      mode: selectedMode 
    };
    setMessages((prev) => [...prev, userMessage]);
    const userInput = input;
    const currentImage = selectedImage;
    setInput("");
    setSelectedImage(null);
    setIsLoading(true);

    try {
      // Check if user wants to practice wrong answers
      let wrongAnswersContext = null;
      if (detectPracticeIntent(userInput)) {
        const wrongAnswers = await fetchWrongAnswersContext();
        if (wrongAnswers.length > 0) {
          // Format wrong answers for context (limit to recent 10)
          wrongAnswersContext = wrongAnswers.slice(0, 10).map(wa => ({
            category: wa.category,
            question: wa.question_text,
            correct_answer: wa.correct_answer,
            user_answer: wa.selected_answer,
            explanation: wa.explanation
          }));
        }
      }

      const response = await fetch(API_ENDPOINTS.TUTOR.ASK, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify({
          question: userInput,
          image: currentImage,
          subject: selectedMode === 'default' ? 'general' : selectedMode,
          session_id: currentSessionId,
          wrong_answers_context: wrongAnswersContext
        }),
      });

      const data = await response.json();

      if (response.ok) {
        const aiMessage = {
          role: "ai",
          content: data.answer || "I received your question but couldn't generate a response.",
          confidence: data.confidence_score,
          tokens: data.tokens_used
        };
        setMessages((prev) => [...prev, aiMessage]);

        // Update current session ID if it was created
        if (data.session_id && !currentSessionId) {
          setCurrentSessionId(data.session_id);
        }
      } else {
        const errorMessage = {
          role: "ai",
          content: `Sorry, I encountered an error: ${data.error || 'Unknown error'}`,
          isError: true
        };
        setMessages((prev) => [...prev, errorMessage]);
      }
    } catch (error) {
      const errorMessage = {
        role: "ai",
        content: "Sorry, I'm having trouble connecting to the server. Please try again later.",
        isError: true
      };
      setMessages((prev) => [...prev, errorMessage]);
      console.error('API Error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSessionSelect = (sessionId) => {
    // Close any open views and navigate to chat
    setShowProgressDashboard(false);
    setShowTestingScreen(false);
    setShowUserProfile(false);
    setShowParentDashboard(false);
    setPracticeCategory(null);
    setCurrentSessionId(sessionId);
  };

  const handleNewSession = (sessionId) => {
    setCurrentSessionId(sessionId);
    setMessages([]);
  };

  const handleProgView = () => {
    setShowProgressDashboard(true);
  };

  const handleTestingView = () => {
    setPracticeCategory(null);
    setShowTestingScreen(true);
  };

  const handlePractice = (category) => {
    setPracticeCategory(category);
    setShowProgressDashboard(false);
    setShowTestingScreen(true);
  };

  const handleProfileView = () => {
    setShowUserProfile(true);
  };

  // Show Link Student Prompt for new parent users
  if (showLinkStudentPrompt) {
    return (
      <div className={`app ${isDarkMode ? "dark-mode" : ""}`}>
        <LinkStudentPrompt 
          onComplete={() => {
            setShowLinkStudentPrompt(false);
            setShowParentDashboard(true);
          }}
          onSkip={() => {
            localStorage.setItem('skipped_link_prompt', 'true');
            setShowLinkStudentPrompt(false);
            setShowParentDashboard(true);
          }}
        />
      </div>
    );
  }

  // Show Parent Dashboard
  if (showParentDashboard) {
    return (
      <div className={`app ${isDarkMode ? "dark-mode" : ""}`}>
        <ParentDashboard onBack={() => setShowParentDashboard(false)} />
      </div>
    );
  }

  // Show Testing Screen
  if (showTestingScreen) {
    return (
      <div className={`app ${isDarkMode ? "dark-mode" : ""}`}>
        <TestingScreen 
          onBack={() => {
            setShowTestingScreen(false);
            setPracticeCategory(null);
          }} 
          initialCategory={practiceCategory}
          practiceMode={practiceCategory !== null}
        />
      </div>
    );
  }

  // Show User Profile
  if (showUserProfile) {
    return (
      <div className={`app ${isDarkMode ? "dark-mode" : ""}`}>
        <UserProfile onBack={() => setShowUserProfile(false)} />
      </div>
    );
  }

  // Show Progress Dashboard
  if (showProgressDashboard) {
    return (
      <div className={`app ${isDarkMode ? "dark-mode" : ""}`}>
        {/* Chat History Sidebar */}
        {showHistory && (
          <div className="history-sidebar">
            <ViewProgress
              viewProgress={handleProgView}
              onTestingView={handleTestingView}
            />
            <ChatHistory
              currentSessionId={currentSessionId}
              onSessionSelect={handleSessionSelect}
              onNewSession={handleNewSession}
            />
            {/* Parent Dashboard button - only for parents */}
            {user?.user_type === 'parent' && (
              <button onClick={() => setShowParentDashboard(true)} className="sidebar-parent-btn">
                📊 Parent Dashboard
              </button>
            )}
            {/* Profile button at bottom-left */}
            <button onClick={handleProfileView} className="sidebar-profile-btn">
              👤 My Profile
            </button>
          </div>
        )}
        
        <div className="app-layout">
          <ChildProgressDashboard onBack={() => setShowProgressDashboard(false)} onPractice={handlePractice} />
        </div>
      </div>
    );
  }

  return (
    <div className={`app ${isDarkMode ? "dark-mode" : ""}`}>
      {/* Chat History Sidebar */}
      {showHistory && (
        <div className="history-sidebar">
          <ViewProgress
            viewProgress={handleProgView}
            onTestingView={handleTestingView}
          />
          <ChatHistory
            currentSessionId={currentSessionId}
            onSessionSelect={handleSessionSelect}
            onNewSession={handleNewSession}
          />
          {/* Parent Dashboard button - only for parents */}
          {user?.user_type === 'parent' && (
            <button onClick={() => setShowParentDashboard(true)} className="sidebar-parent-btn">
              📊 Parent Dashboard
            </button>
          )}
          {/* Profile button at bottom-left */}
          <button onClick={handleProfileView} className="sidebar-profile-btn">
            👤 My Profile
          </button>
        </div>
      )}

      {/* Main App Layout */}
      <div className="app-layout">
        {/* Header */}
        <div className="header">
          <div className="header-left">
            <button
              className="toggle-history-btn"
              onClick={() => setShowHistory(!showHistory)}
            >
              {showHistory ? '←' : '→'}
            </button>

            <div className="header-brand">
              <img src={logo} alt="Logo" className="header-logo" />
              <div className="header-text">
                <span className="brand-name">Brain Wave</span>
                <span className="brand-subtitle">Brain mode</span>
              </div>
            </div>
          </div>

          <div className="header-right">
            <div className="user-menu">
              <button
                type="button"
                className="user-menu-button"
                onClick={() => setShowUserMenu((open) => !open)}
              >
                <div className="user-avatar-pill">
                  {(user?.username || 'U').charAt(0).toUpperCase()}
                </div>
                <span className="user-menu-name">
                  {user?.username || 'User'}
                </span>
                <span className="user-menu-chevron">▾</span>
              </button>

              {showUserMenu && (
                <div className="user-menu-dropdown">
                  <button
                    type="button"
                    className="menu-item"
                    onClick={() => {
                      setIsDarkMode(!isDarkMode);
                      setShowUserMenu(false);
                    }}
                  >
                    <span className="menu-item-icon">
                      {isDarkMode ? '☀️' : '🌙'}
                    </span>
                    <span>{isDarkMode ? 'Light mode' : 'Dark mode'}</span>
                  </button>

                  <button
                    type="button"
                    className="menu-item logout-item"
                    onClick={() => {
                      setShowUserMenu(false);
                      logout();
                    }}
                  >
                    <span className="menu-item-icon">⎋</span>
                    <span>Logout</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className={`main-content ${messages.length === 0 ? "no-messages" : ""}`}>
          {messages.length > 0 && (
            <div className="chat-box" ref={chatBoxRef}>
              {messages.map((msg, i) => (
                <div key={i} className={`message ${msg.role === "user" ? "user" : "ai"}`}>
                  {msg.role === "ai" ? (
                    <div className="ai-response">
                      <MarkdownRenderer content={msg.content} />
                    </div>
                  ) : (
                    <>
                      {msg.content}
                      {msg.image && (
                        <img src={msg.image} alt="Uploaded" className="message-image" />
                      )}
                    </>
                  )}
                </div>
              ))}
              {isLoading && (
                <div className="message ai">
                  <div className="ai-response">
                    <div className="voice-wave">
                      <span className="bar"></span>
                      <span className="bar"></span>
                      <span className="bar"></span>
                      <span className="bar"></span>
                      <span className="bar"></span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {messages.length === 0 && (
            <div className="logo-display">
              <img src={logo} alt="Logo" className="logo" />
              <h2>Welcome to Brain Wave</h2>
              <p>Ask me anything and I'll help you learn!</p>
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="input-container">
          <form onSubmit={handleSubmit} className="input-form">
            {selectedImage && (
              <div className="image-preview-container">
                <img src={selectedImage} alt="Preview" className="image-preview" />
                <button type="button" className="remove-image-btn" onClick={() => setSelectedImage(null)}>×</button>
              </div>
            )}
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleImageSelect}
              style={{ display: 'none' }}
              accept="image/*"
            />
            <button type="button" className="image-upload-btn" onClick={() => fileInputRef.current.click()}>
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path>
              </svg>
            </button>
            <div className="mode-picker">
              <button
                type="button"
                className="mode-pill"
                onClick={() => setShowModeMenu((open) => !open)}
              >
                <span className="mode-pill-label">{currentModeLabel}</span>
                <span className="mode-pill-chevron">▾</span>
              </button>

              {showModeMenu && (
                <div className="mode-menu">
                  {modeOptions.map((mode) => (
                    <button
                      key={mode.value}
                      type="button"
                      className={`mode-menu-item ${
                        selectedMode === mode.value ? "active" : ""
                      }`}
                      onClick={() => {
                        setSelectedMode(mode.value);
                        setShowModeMenu(false);
                      }}
                    >
                      {mode.label}
                    </button>
                  ))}
                </div>
              )}
            </div>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask me anything..."
              disabled={isLoading}
            />
            <button type="submit" className="send-btn" disabled={isLoading || (!input.trim() && !selectedImage)}>
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

// Main App component with authentication
function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

const AppContent = () => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="loading-screen">
        <img src={logo} alt="Brain Wave" />
        <div>Loading...</div>
      </div>
    );
  }

  return user ? <ChatApp /> : <AuthScreen />;
};

export default App;
