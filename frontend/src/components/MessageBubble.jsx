export default function MessageBubble({ message }) {
  const isUser = message.role === 'user';
  const isError = message.role === 'error';

  return (
    <div className={`message-row ${isUser ? 'message-row--user' : 'message-row--assistant'}`}>
      <div className={`message-bubble ${isUser ? 'message-bubble--user' : ''} ${isError ? 'message-bubble--error' : ''}`}>
        <span className="message-role">
          {isUser ? 'You' : isError ? 'Error' : 'Assistant'}
        </span>
        <div className="message-content">{message.content}</div>
        {message.toolUsed && (
          <div className="message-tool-badge">Tool: {message.toolUsed}</div>
        )}
        <span className="message-time">{message.timestamp}</span>
      </div>
    </div>
  );
}
