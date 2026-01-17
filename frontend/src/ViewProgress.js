import React, { useState, useEffect } from 'react';
import { useAuth } from './AuthContext';
import TinyCircles from './TinyCircles';

const ViewProgress = ({ viewProgress, onTestingView }) => {
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(false);
  }, []);

  const handleClick = () => {
    viewProgress();
  };

  return (
    <div className="progress-history">
      <div className="progress-history-header">
        <h3>Progress</h3>
        <button type="button" onClick={handleClick} className="new-chat-btn">
          Show more
        </button>
      </div>
      <TinyCircles />
      
      {/* Practice Tests button between gauges and chat history */}
      <button 
        type="button" 
        onClick={onTestingView} 
        className="sidebar-practice-btn"
      >
        📝 Practice Tests
      </button>
    </div>
  );
};

export default ViewProgress;
