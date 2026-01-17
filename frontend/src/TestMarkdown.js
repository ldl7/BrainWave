import React from 'react';
import ReactMarkdown from 'react-markdown';

function TestMarkdown() {
  const testMarkdown = `
# Test Header 1
## Test Header 2
### Test Header 3

This is **bold text** and this is *italic text*.

Here's a list:
- Item 1
- Item 2
- Item 3

And a numbered list:
1. First item
2. Second item
3. Third item

Here's some \`inline code\` and a code block:

\`\`\`javascript
function test() {
  console.log("Hello World");
}
\`\`\`

> This is a blockquote

---

**End of test**
  `;

  return (
    <div style={{ padding: '20px', maxWidth: '800px' }}>
      <h1>Markdown Test Page</h1>
      
      <h2>Raw Markdown Text:</h2>
      <pre style={{ background: '#f5f5f5', padding: '10px', fontSize: '12px' }}>
        {testMarkdown}
      </pre>
      
      <h2>Rendered Markdown:</h2>
      <div style={{ border: '1px solid #ccc', padding: '20px', background: '#fff' }}>
        <ReactMarkdown className="markdown-content">
          {testMarkdown}
        </ReactMarkdown>
      </div>
    </div>
  );
}

export default TestMarkdown;
