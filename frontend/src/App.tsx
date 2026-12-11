import "./App.css";

import { useState, useEffect } from "react";
import FileUpload from "./components/FileUpload";
import DocumentList from "./components/DocumentList";
import Chat from "./components/Chat";
import type { Document, Conversation, ChatMessage } from "./types";
import {
  fetchDocuments as fetchDocumentsFromApi,
  deleteDocument as deleteDocumentFromApi,
  fetchConversations as fetchConversationsFromApi,
  fetchConversation as fetchConversationFromApi,
  removeConversation as removeConversationFromApi
} from "./services/api";

import AppLogo from "./components/AppLogo";

function App() {
  // State
  const [selectedDocument, setSelectedDocument] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<
    number | null
  >(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const [isLoadingDocuments, setIsLoadingDocuments] = useState(true);
  const [isLoadingConversations, setIsLoadingConversations] = useState(true);
  const [isLoadingConversation, setIsLoadingConversation] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  const fetchDocuments = async () => {
    try {
      setError(null);

      const data = await fetchDocumentsFromApi();
      setDocuments(data);
    } catch (error) {
      console.error("Error fetching documents:", error);

      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError("Something went wrong");
      }
    } finally {
      setIsLoadingDocuments(false);
    }

  };

  const deleteDocument = async (documentId: string) => {
    try {
      setError(null);

      await deleteDocumentFromApi(documentId);

      await fetchDocuments();

      if (selectedDocument === documentId) {
        setSelectedDocument(null);
      }
    } catch (error) {
      console.error("Error deleting file:", error);

      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError("Something went wrong");
      }

      throw error;
    } 
  };

  const fetchConversations = async () => {
    try {
      setError(null);

      const data = await fetchConversationsFromApi();
      setConversations(data);
    } catch (error) {
      console.error("Error fetching conversations:", error);

      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError("Something went wrong");
      }
    } finally {
      setIsLoadingConversations(false);
    }
  };

  const selectConversation = async (conversationId: number) => {
    try {
      setError(null);
      setIsLoadingConversation(true);

      const data = await fetchConversationFromApi(conversationId);

      setActiveConversationId(conversationId);
      setMessages(
        data.messages.map((message) => ({
            id: String(message.id),
            role: message.role,
            content: message.content,
        }))
      );

    } catch (error) {
      console.error("Error selecting conversation:", error);

      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError("Something went wrong");
      }
    }finally {
      setIsLoadingConversation(false);
    }
  };

  const deleteConversation = async (conversationId: number) => {
    try {
      setError(null);

      await removeConversationFromApi(conversationId);

      await fetchConversations();

      if (activeConversationId === conversationId) {
        setMessages([]);
        setActiveConversationId(null);
      }
    } catch (error) {
      console.error("Error deleting conversation:", error);

      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError("Something went wrong");
      }

      throw error;
    }
  };

  const handleConversationCreated = async (conversationId: number) => {
    setActiveConversationId(conversationId);
    await fetchConversations();
  };

  const createNewChat= () => {
    setMessages([]);
    setActiveConversationId(null);
    setError(null);
  };

  useEffect(() => {
    fetchDocuments();
    fetchConversations();
  }, []);

  return (
    <div className="app-shell">
      {isSidebarOpen && (
        <div
          className="sidebar-backdrop"
          onClick={() => setIsSidebarOpen(false)}
        />
      )}
      <aside className={`sidebar ${isSidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <AppLogo size={42} />
          <div className="brand-text">
            <span>Document AI Assistant</span>
          </div>
        </div>

        <button
          className="new-chat-button"
          onClick={() => {
            createNewChat();
            setIsSidebarOpen(false);
          }}
        >
          <span>+</span>
          New Chat
        </button>

        <div className="sidebar-content">
          <section className="upload-section">
            <div className="documents-header">
              <h2>Documents</h2>
              <span className="document-count">{documents.length}</span>
            </div>
            <FileUpload
              onFileSelect={setSelectedFile}
              onUploadSuccess={fetchDocuments}
            />
          </section>

          <section className="documents-section">
            <DocumentList
              documents={documents}
              selectedDocumentId={selectedDocument}
              onDocumentSelect={(documentId) => {
                documentId === selectedDocument
                  ? setSelectedDocument(null)
                  : setSelectedDocument(documentId);
              }}
              onDocumentDelete={deleteDocument}
              isLoading={isLoadingDocuments}
            />
          </section>

          <section className="conversations-section">
            <h2>Recent Conversations</h2>
            {isLoadingConversations ? (
              <div className="loading-state">
                Loading conversations...
              </div>
            ) : conversations.length === 0 ? (
              <div className="empty-conversations">
                <p>No conversations yet</p>
                <span>Start a new chat to begin.</span>
              </div>
            ) : (
              conversations.map((conversation) => (
                <div
                  key={conversation.id}
                  className={`conversation-item ${
                    activeConversationId === conversation.id ? "active" : ""
                  }`}
                  onClick={() => {
                    selectConversation(conversation.id);
                    setIsSidebarOpen(false);
                  }}
                >
                  <span className="conversation-icon">▤</span>

                  <span className="conversation-title">
                    {conversation.title}
                  </span>

                  <button
                    className="conversation-delete"
                    aria-label="Delete conversation"
                    title="Delete conversation"
                    onClick={(event) => {
                      event.stopPropagation();
                      deleteConversation(conversation.id);
                    }}
                  >
                    ×
                  </button>
                </div>
              ))
            )}
          </section>
        </div>

        <div className="sidebar-footer">
          <span className="status-indicator"></span>
          Local AI Engine
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <button
            className="sidebar-toggle"
            onClick={() => setIsSidebarOpen(true)}
            aria-label="Open menu"
          >
            ☰
          </button>

          <div>
            <h2>
              {activeConversationId === null
                ? "New Conversation"
                : conversations.find((c) => c.id === activeConversationId)?.title || "Conversation"}
            </h2>
          </div>
        </header>

        {error && <div className="global-error">{error}</div>}

        <Chat 
          selectedDocumentId={selectedDocument}
          messages={messages}
          setMessages={setMessages}
          activeConversationId={activeConversationId}
          onConversationCreated={handleConversationCreated}
          isLoadingConversation={isLoadingConversation}
        />
      </main>
    </div>
  );
}

export default App;
