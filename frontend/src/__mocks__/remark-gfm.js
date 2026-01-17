// Mock remark-gfm plugin for testing
const remarkGfm = () => {
  // Return a simple plugin function that does nothing
  return (tree) => tree;
};

export default remarkGfm;
