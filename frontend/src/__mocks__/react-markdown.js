import React from 'react';

// Mock ReactMarkdown component for testing
const ReactMarkdown = ({ children, className, components, ...props }) => {
  // Simple mock that renders content as-is for testing
  if (typeof children === 'string') {
    return <div className={className} data-testid="react-markdown">{children}</div>;
  }
  
  return (
    <div className={className} data-testid="react-markdown">
      {children}
    </div>
  );
};

export default ReactMarkdown;
