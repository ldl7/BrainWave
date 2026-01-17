import { render, screen } from '@testing-library/react';
import App from './App';

test('renders Brain Wave app', () => {
  render(<App />);
  const appElement = screen.getByText(/Brain Wave/i);
  expect(appElement).toBeInTheDocument();
});

test('renders chat interface', () => {
  render(<App />);
  const chatButton = screen.getByText(/Chat/i);
  expect(chatButton).toBeInTheDocument();
});

test('renders input placeholder', () => {
  render(<App />);
  const inputElement = screen.getByPlaceholderText(/How can Brain help?/i);
  expect(inputElement).toBeInTheDocument();
});
