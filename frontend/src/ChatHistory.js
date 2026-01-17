import React, { useState, useEffect } from 'react';
import { useAuth } from './AuthContext';
import { API_ENDPOINTS } from './config/api';

const ChatHistory = ({ currentSessionId, onSessionSelect, onNewSession }) => {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { getAuthHeaders } = useAuth();

  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    try {
      const response = await fetch(API_ENDPOINTS.CHAT.SESSIONS, {
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        }
      });

      if (response.ok) {
        const data = await response.json();
        setSessions(data.sessions);
      } else {
        setError('Failed to load chat history');
      }
    } catch (error) {
      setError('Network error loading chat history');
    } finally {
      setLoading(false);
    }
  };

  const createNewSession = async () => {
    try {
      console.log('[CHAT_HISTORY] Creating new session...');
      console.log('[CHAT_HISTORY] Auth headers:', getAuthHeaders());
      
      const response = await fetch(API_ENDPOINTS.CHAT.SESSIONS, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify({
          title: `Chat ${new Date().toLocaleString()}`
        })
      });

      console.log('[CHAT_HISTORY] Response status:', response.status);
      
      if (response.ok) {
        const data = await response.json();
        console.log('[CHAT_HISTORY] Session created:', data);
        await loadSessions(); // Refresh the list
        onNewSession(data.session_id);
        setError(''); // Clear any previous errors
      } else {
        const errorData = await response.text();
        console.error('[CHAT_HISTORY] Session creation failed:', response.status, errorData);
        setError(`Failed to create new session: ${response.status} ${errorData}`);
      }
    } catch (error) {
      console.error('[CHAT_HISTORY] Network error:', error);
      setError(`Network error creating session: ${error.message}`);
    }
  };

  const deleteSession = async (sessionId, e) => {
    e.stopPropagation(); // Prevent session selection
    
    if (!window.confirm('Are you sure you want to delete this chat session?')) {
      return;
    }

    try {
      const response = await fetch(API_ENDPOINTS.CHAT.SESSION(sessionId), {
        method: 'DELETE',
        headers: {
          ...getAuthHeaders()
        }
      });

      if (response.ok) {
        await loadSessions(); // Refresh the list
        if (currentSessionId === sessionId) {
          onNewSession(null); // Clear current session if it was deleted
        }
      } else {
        setError('Failed to delete session');
      }
    } catch (error) {
      setError('Network error deleting session');
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) {
      return 'Unknown date';
    }
    
    try {
      const date = new Date(dateString);
      
      // Check if date is valid
      if (isNaN(date.getTime())) {
        console.warn(`[CHAT_HISTORY] Invalid date: ${dateString}`);
        return 'Invalid date';
      }
      
      const now = new Date();
      const diffTime = Math.abs(now - date);
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      
      if (diffDays === 1) {
        return 'Today';
      } else if (diffDays === 2) {
        return 'Yesterday';
      } else if (diffDays <= 7) {
        return `${diffDays - 1} days ago`;
      } else {
        return date.toLocaleDateString();
      }
    } catch (error) {
      console.error(`[CHAT_HISTORY] Error formatting date: ${dateString}`, error);
      return 'Date error';
    }
  };

  if (loading) {
    return (
      <div className="chat-history">
        <div className="chat-history-header">
          <h3>Chat History</h3>
        </div>
        <div className="loading">Loading...</div>
      </div>
    );
  }

  return (
    <div className="chat-history">
      <div className="chat-history-header">
        <h3>History</h3>
        <button onClick={createNewSession} className="new-chat-btn">
          +
        </button>
      </div>
      
      {error && <div className="error-message">{error}</div>}
      
      <div className="sessions-list">
        {sessions.length === 0 ? (
          <div className="no-sessions">
            <p>No chat history yet.</p>
            <button onClick={createNewSession} className="start-chat-btn">
              Start your first chat
            </button>
          </div>
        ) : (
          sessions.map((session) => (
            <div
              key={session.session_id}
              className={`session-item ${currentSessionId === session.session_id ? 'active' : ''}`}
              onClick={() => onSessionSelect(session.session_id)}
            >
              <div className="session-content">
                <div className="session-title">{session.title}</div>
                <div className="session-date">{formatDate(session.created_at)}</div>
              </div>
              <button
                className="delete-session-btn"
                onClick={(e) => deleteSession(session.session_id, e)}
                title="Delete session"
              >
                ×
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default ChatHistory;
