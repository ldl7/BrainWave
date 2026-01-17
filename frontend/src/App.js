import React, { useState, useRef, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";
import logo from "./bw_logo.png";
import { API_ENDPOINTS } from './config/api';

// Markdown renderer component using ReactMarkdown
const MarkdownRenderer = ({ content }) => {
  return (
    <ReactMarkdown 
      className="markdown-content"
      remarkPlugins={[remarkGfm]}
      components={{
        h1: ({node, ...props}) => <h1 className="markdown-h1" {...props} />,
        h2: ({node, ...props}) => <h2 className="markdown-h2" {...props} />,
        h3: ({node, ...props}) => <h3 className="markdown-h3" {...props} />,
        strong: ({node, ...props}) => <strong className="markdown-strong" {...props} />,
        em: ({node, ...props}) => <em className="markdown-em" {...props} />,
        ul: ({node, ...props}) => <ul className="markdown-ul" {...props} />,
        ol: ({node, ...props}) => <ol className="markdown-ol" {...props} />,
        li: ({node, ...props}) => <li className="markdown-li" {...props} />,
        code: ({node, inline, ...props}) => 
          inline ? <code className="markdown-code-inline" {...props} /> : <code className="markdown-code-block" {...props} />,
        blockquote: ({node, ...props}) => <blockquote className="markdown-blockquote" {...props} />,
      }}
    >
      {content || ''}
    </ReactMarkdown>
  );
};


function App() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [activeSection, setActiveSection] = useState("chat");
  const [selectedMode, setSelectedMode] = useState("default");
  const [selectedImage, setSelectedImage] = useState(null);
  const chatBoxRef = useRef(null);
  const fileInputRef = useRef(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem('darkMode');
    if (saved) setIsDarkMode(JSON.parse(saved));
  }, []);

  useEffect(() => {
    localStorage.setItem('darkMode', JSON.stringify(isDarkMode));
  }, [isDarkMode]);
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', isDarkMode ? 'dark' : 'light');
  }, [isDarkMode]);
  useEffect(() => {
    if (chatBoxRef.current) {
      chatBoxRef.current.scrollTop = chatBoxRef.current.scrollHeight;
    }
  }, [messages]);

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

  const handleSend = async () => {
    if (!input.trim() && !selectedImage) return;
    
    const userMessage = { 
      role: "user", 
      content: input, 
      image: selectedImage,
      mode: selectedMode 
    };
    setMessages((prev) => [...prev, userMessage]);
    const currentImage = selectedImage;
    setInput("");
    setSelectedImage(null);
    setIsLoading(true);

    try {
      // Real API call to backend
      const response = await fetch(API_ENDPOINTS.TUTOR.ASK, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: input,
          image: currentImage,
          subject: selectedMode === 'default' ? 'general' : selectedMode,
          student_id: 'frontend-user',
          session_id: Date.now().toString()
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
      } else {
        // Handle API errors gracefully
        const errorMessage = {
          role: "ai",
          content: `Sorry, I encountered an error: ${data.error || 'Unknown error'}`,
          isError: true
        };
        setMessages((prev) => [...prev, errorMessage]);
      }
    } catch (error) {
      // Handle network errors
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

  const sidebarItems = [
    { icon: "💬", label: "Chat", key: "chat" },
    { icon: "🎤", label: "Voice", key: "voice" },
    { icon: "🖼️", label: "Imagine", key: "imagine" },
    { icon: "📁", label: "Projects", key: "projects" },
    { icon: "📜", label: "History", key: "history" },
  ];

  const modes = [
    { value: "default", label: "Default" },
    { value: "math", label: "Math" },
    { value: "english", label: "English" },
    { value: "science", label: "Science" },
    { value: "history", label: "History" },
  ];

  return (
    <div className={`app ${isDarkMode ? 'dark-mode' : ''}`}>
      <div className="sidebar">
        <div className="sidebar-header">
          <img src={logo} alt="Logo" className="logo" />
        </div>
        <div className="sidebar-items">
          {sidebarItems.map((item) => (
            <div
              key={item.key}
              className={`sidebar-item ${activeSection === item.key ? "active" : ""}`}
              onClick={() => setActiveSection(item.key)}
            >
              <span className="sidebar-icon">{item.icon}</span>
              <span className="sidebar-label">{item.label}</span>
            </div>
          ))}
        </div>
        <div className="sidebar-footer">

          <div
            className="dark-mode-toggle"
            onClick={() => setIsDarkMode(!isDarkMode)}
          >
            <div className={`toggle-switch ${isDarkMode ? "active" : ""}`}>
              <div className="toggle-knob"></div>
            </div>
          </div>
        </div>
      </div>
      <div className={`main-content ${messages.length === 0 ? "no-messages" : ""}`}>
        {activeSection === "chat" && (
          <>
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
                        {msg.mode !== "default" && (
                          <span className="mode-indicator"> ({msg.mode})</span>
                        )}
                      </>
                    )}
                  </div>
                ))}
                {isLoading && (
                  <div >
                    <div className="avatar ai-avatar">
                    </div>
                    <div >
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
                <h1>Brain Wave</h1>
              </div>
            )}
            <div className="input-wrapper">
              <div className="input-container">
                {selectedImage && (
                  <div className="image-preview-container">
                    <img src={selectedImage} alt="Preview" className="image-preview" />
                    <button className="remove-image-btn" onClick={() => setSelectedImage(null)}>×</button>
                  </div>
                )}
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={handleImageSelect}
                  style={{ display: 'none' }}
                  accept="image/*"
                />
                <button className="image-upload-btn" onClick={() => fileInputRef.current.click()}>
                  <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path>
                  </svg>
                </button>
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                      e.preventDefault();
                      handleSend();
                    }
                  }}
                  placeholder="testing"
                />
                <select
                  value={selectedMode}
                  onChange={(e) => setSelectedMode(e.target.value)}
                  className="mode-dropdown"
                >
                  {modes.map((mode) => (
                    <option key={mode.value} value={mode.value}>
                      {mode.label}
                    </option>
                  ))}
                </select>
                <button onClick={handleSend}>Ask</button>
              </div>
            </div>
          </>
        )}
        {activeSection === "voice" && <div className="section-content">Voice Page</div>}
        {activeSection === "imagine" && <div className="section-content">Imagine Page</div>}
        {activeSection === "projects" && <div className="section-content">Projects Page</div>}
        {activeSection === "history" && <div className="section-content">History Page</div>}
      </div>
    </div>
  );
}

export default App;