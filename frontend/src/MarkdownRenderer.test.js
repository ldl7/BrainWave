import { render, screen } from '@testing-library/react';
import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

// Test the MarkdownRenderer component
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

describe('MarkdownRenderer', () => {
  test('renders simple text content', () => {
    render(<MarkdownRenderer content="Hello, world!" />);
    const contentElement = screen.getByText(/Hello, world!/i);
    expect(contentElement).toBeInTheDocument();
  });

  test('renders with markdown class', () => {
    render(<MarkdownRenderer content="Test content" />);
    const markdownElement = screen.getByTestId('react-markdown');
    expect(markdownElement).toHaveClass('markdown-content');
  });

  test('handles empty content', () => {
    render(<MarkdownRenderer content="" />);
    const markdownElement = screen.getByTestId('react-markdown');
    expect(markdownElement).toBeInTheDocument();
  });

  test('handles null content', () => {
    render(<MarkdownRenderer content={null} />);
    const markdownElement = screen.getByTestId('react-markdown');
    expect(markdownElement).toBeInTheDocument();
  });

  test('renders markdown formatting', () => {
    const markdownContent = "# Header\n\n**Bold text** and *italic text*";
    render(<MarkdownRenderer content={markdownContent} />);
    const markdownElement = screen.getByTestId('react-markdown');
    expect(markdownElement).toBeInTheDocument();
    expect(markdownElement).toHaveTextContent('Header');
    expect(markdownElement).toHaveTextContent('Bold text');
    expect(markdownElement).toHaveTextContent('italic text');
  });
});
