import { useState, useRef, useEffect } from "react";

import type { ChatMessage } from "../types";

import { sendChatMessage } from "../services/api";

import ReactMarkdown from "react-markdown";
import AppLogo from "./AppLogo";

interface ChatProps {
  selectedDocumentId: string | null;
  messages: ChatMessage[];
  setMessages: React.Dispatch<React.SetStateAction<ChatMessage[]>>;
  activeConversationId: number | null;
  onConversationCreated: (conversationId: number) => void;
  isLoadingConversation: boolean;
}

function Chat({
  selectedDocumentId,
  messages,
  setMessages,
  activeConversationId,
  onConversationCreated,
  isLoadingConversation,
}: ChatProps) {
  const [query, setQuery] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [expandedSources, setExpandedSources] = useState<Set<string>>(
    new Set(),
  );
  const [failedQuery, setFailedQuery] = useState<string | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    setError(null);
    setExpandedSources(new Set());
    setFailedQuery(null);
    setQuery("");
  }, [activeConversationId]);

  useEffect(() => {
    const textarea = textareaRef.current;
    if (!textarea) return;

    textarea.style.height = "24px";

    const newHeight = Math.min(textarea.scrollHeight, 160);
    textarea.style.height = `${newHeight}px`;

    textarea.style.overflowY = textarea.scrollHeight > 160 ? "auto" : "hidden";
  }, [query]);

  const handleKeyDown = (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && event.shiftKey === false) {
      event.preventDefault();
      handleSend();
    }
  };

  const toggleSource = (sourceId: string) => {
    setExpandedSources((prev) => {
      const updated = new Set(prev);

      if (updated.has(sourceId)) {
        updated.delete(sourceId);
      } else {
        updated.add(sourceId);
      }

      return updated;
    });
  };

  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({
        behavior: "smooth",
      });
    }
  }, [messages, isLoading]);

  const handleSend = async (retryQuery?: string) => {
    const currentQuery = (retryQuery ?? query).trim();
    if (!currentQuery || isLoading) return;

    const newMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: currentQuery,
    };

    if (retryQuery === undefined) {
      setMessages((prev) => [...prev, newMessage]);
      setQuery("");
    }

    try {
      setIsLoading(true);
      setError(null);

      const data = await sendChatMessage(
        currentQuery,
        selectedDocumentId,
        activeConversationId,
      );
      onConversationCreated(data.conversation_id);

      setFailedQuery(null);

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: data.answer,
        sources: data.sources,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error("Error sending message:", error);
      setFailedQuery(currentQuery);

      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError("Something went wrong");
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {isLoadingConversation ? (
          <div className="loading-state">Loading conversation...</div>
        ) : messages.length === 0 ? (
          <div className="welcome-screen">
            <AppLogo size={64} />

            <h2>How can I help you today?</h2>

            <p>Ask questions about your uploaded documents.</p>
          </div>
        ) : (
          messages.map((message) => (
            <div key={message.id} className={`message message-${message.role}`}>
              <div className="message-bubble">
                <strong>{message.role === "user" ? "You" : "Assistant"}</strong>
                {message.role === "assistant" ? (
                  <ReactMarkdown>{message.content}</ReactMarkdown>
                ) : (
                  <p>{message.content}</p>
                )}

                {message.role === "assistant" &&
                  message.sources &&
                  message.sources.length > 0 && (
                    <div className="message-sources">
                      <strong>Sources ({message.sources.length})</strong>

                      {message.sources.map((source) => {
                        const sourceId = `${source.document_id}-${source.chunk_index}`;
                        const isExpanded = expandedSources.has(sourceId);

                        return (
                          <div className="source-item" key={sourceId}>
                            <div className="source-header">
                              <span className="source-filename">
                                {source.filename}
                              </span>

                              <button
                                className="source-toggle"
                                onClick={() => toggleSource(sourceId)}
                              >
                                {isExpanded
                                  ? "Hide excerpt −"
                                  : "Show excerpt +"}
                              </button>
                            </div>

                            {isExpanded && (
                              <div className="source-excerpt">
                                {source.text}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
              </div>
            </div>
          ))
        )}

        {isLoading && (
          <div className="message message-assistant">
            <div className="message-bubble">
              <strong>Assistant</strong>
              <p>Analyzing documents...</p>
            </div>
          </div>
        )}

        {error && <div className="chat-error">{error}</div>}

        <div ref={messagesEndRef} />
      </div>

      <div className="chat-composer">
        <div className="composer-input-row">
          <textarea
            ref={textareaRef}
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask anything about your documents..."
            rows={1}
          />

          <button
            className="btn btn-primary send-button"
            onClick={() => handleSend()}
            disabled={isLoading || isLoadingConversation || !query.trim()}
          >
            ↑
          </button>
        </div>
      </div>
    </div>
  );
}

export default Chat;
