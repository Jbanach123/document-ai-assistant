export interface Document{
    document_id: string;
    filename: string;
    chunks_count: number;
    description?: string;
    status: DocumentStatus;
}

export interface ChatSource{
    filename: string
    document_id: string
    chunk_index: number
    text: string
    distance: number
}

export interface ChatResponse{
    query: string
    answer: string
    sources: ChatSource[],
    conversation_id: number;
}

type DocumentStatus = "uploading" | "ready" | "error";

export const documents: Document[] = [
    {
        document_id: "abc-123",
        filename: "python.pdf",
        chunks_count: 12,
        status: "ready"
    },
    {
        document_id: "xyz-456",
        filename: "machine-learning.txt",
        chunks_count: 8,
        status: "uploading"
    }
];

function getDocumentCount(items: Document[]): number {
    return items.length;
}

function getTotalChunks(items: Document[]): number {
    return items.reduce((total, item) => total + item.chunks_count, 0);
}

function getPDFDocuments(items: Document[]): Document[] {
    return items.filter(item => item.filename.endsWith(".pdf"));
}

function getDocumentsNames(items:Document[]):string[] {
    return items.map(item => item.filename);
}

export interface Message {
    id: number,
    role: "user" | "assistant";
    content: string;
    created_at: string;
}

export interface Conversation {
    id: number;
    title: string;
    created_at: string;
    updated_at: string;
}

export interface ConversationDetails {
    conversation: Conversation;
    messages: Message[];
}

export interface ChatMessage {
    id: string;
    role: "user" | "assistant";
    content: string;
    sources?: ChatSource[];
}


console.log(getDocumentCount(documents)); // returns 2
console.log(getTotalChunks(documents)); // returns 20
console.log(getPDFDocuments(documents)); // returns the PDF document
console.log(getDocumentsNames(documents)); // returns ["python.pdf", "machine-learning.txt"]