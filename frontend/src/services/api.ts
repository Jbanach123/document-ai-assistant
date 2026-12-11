import type {
  Document,
  ChatResponse,
  Conversation,
  ConversationDetails,
} from "../types";

const API_URL = import.meta.env.VITE_API_URL;

if (!API_URL) {
  throw new Error("VITE_API_URL is not defined in .env");
}
async function handleApiError(
  response: Response,
  defaultError: string,
): Promise<never> {
  let message = defaultError;

  try {
    const errorData = await response.json();

    if (typeof errorData.detail === "string") {
      message = errorData.detail;
    }
  } catch {
    // Response does not contain valid JSON
  }

  throw new Error(message);
}

async function apiFetch(
  url: string,
  options?: RequestInit,
  defaultError = "API request failed",
): Promise<Response> {
  const response = await fetch(url, options);

  if (!response.ok) {
    await handleApiError(response, defaultError);
  }

  return response;
}

export async function fetchDocuments(): Promise<Document[]> {
  const response = await apiFetch(
    `${API_URL}/documents`,
    undefined,
    "Failed to fetch documents",
  );

  return response.json();
}

export async function deleteDocument(documentId: string): Promise<void> {
  await apiFetch(
    `${API_URL}/documents/${documentId}`,
    {
      method: "DELETE",
    },
    "Delete failed",
  );
}

export async function uploadDocument(file: File): Promise<void> {
  const formData = new FormData();
  formData.append("file", file);

  await apiFetch(
    `${API_URL}/documents/upload`,
    {
      method: "POST",
      body: formData,
    },
    "Upload failed",
  );
}

export async function sendChatMessage(
  query: string,
  documentId: string | null,
  conversationId: number | null,
): Promise<ChatResponse> {
  const response = await apiFetch(
    `${API_URL}/chat`,
    {
      method: "POST",
      body: JSON.stringify({
        query,
        n_results: 3,
        document_id: documentId,
        conversation_id: conversationId,
      }),
      headers: {
        "Content-Type": "application/json",
      },
    },
    "Failed to send question"
  );

  return response.json();
}

export async function fetchConversations(): Promise<Conversation[]> {
  const response = await apiFetch(
    `${API_URL}/conversations`,
    undefined,
    "Failed to fetch conversations"
  );

  return response.json();
}

export async function fetchConversation(
  conversationId: number,
): Promise<ConversationDetails> {
  const response = await apiFetch(
    `${API_URL}/conversations/${conversationId}`,
    undefined,
    "Failed to fetch conversation details"
  );
  
  return response.json();
}

export async function removeConversation(
  conversationId: number,
): Promise<void> {
  await apiFetch(
    `${API_URL}/conversations/${conversationId}`,
    {
      method: "DELETE",
    },
    "Delete failed",
  );
}
