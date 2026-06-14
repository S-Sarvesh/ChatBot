import { useState, useCallback } from 'react';
import ChatWindow from '../components/ChatWindow';
import ChatInput from '../components/ChatInput';
import { sendMessage } from '../api/chatApi';

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const getTimestamp = () => {
    return new Date().toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const buildHistory = useCallback((msgs) => {
    return msgs
      .filter((m) => m.role === 'user' || m.role === 'assistant')
      .map((m) => ({ role: m.role, content: m.content }));
  }, []);

  const handleSend = useCallback(async (text) => {
    setError(null);

    const userMessage = {
      role: 'user',
      content: text,
      timestamp: getTimestamp(),
    };

    setMessages((prev) => {
      const updated = [...prev, userMessage];

      (async () => {
        setIsLoading(true);
        try {
          const history = buildHistory(updated);
          const pastHistory = history.slice(0, -1);
          const data = await sendMessage(text, pastHistory);

          const assistantMessage = {
            role: 'assistant',
            content: data.response,
            timestamp: getTimestamp(),
            toolUsed: data.tool_used || null,
          };

          setMessages((prev) => [...prev, assistantMessage]);
        } catch (err) {
          const errorMessage = {
            role: 'error',
            content: err.message || 'Something went wrong. Please try again.',
            timestamp: getTimestamp(),
          };
          setMessages((prev) => [...prev, errorMessage]);
          setError(err.message);
        } finally {
          setIsLoading(false);
        }
      })();

      return updated;
    });
  }, [buildHistory]);

  const handleClear = () => {
    setMessages([]);
    setError(null);
  };

  return (
    <div className="chat-page">
      <header className="chat-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>ChatBot</h1>
        {messages.length > 0 && (
          <button id="clear-chat-button" className="chat-clear-btn" onClick={handleClear}>
            Clear
          </button>
        )}
      </header>

      {error && (
        <div className="chat-error-banner" role="alert">
          {error}
          <button className="error-dismiss" onClick={() => setError(null)}>✕</button>
        </div>
      )}

      <ChatWindow messages={messages} isLoading={isLoading} />
      <ChatInput onSend={handleSend} isLoading={isLoading} />
    </div>
  );
}
