import DocumentItem from './DocumentItem'
import type { Document } from '../types'

interface DocumentListProps {
    documents: Document[];
    selectedDocumentId: string | null;
    onDocumentSelect: (documentId: string) => void;
    onDocumentDelete: (documentId: string) => Promise<void>;
    isLoading: boolean;
}



function DocumentList({ documents, selectedDocumentId, onDocumentSelect, onDocumentDelete, isLoading }: DocumentListProps) {
    
    if (isLoading) {
            return (
                <div className="loading-state">
                Loading documents...
                </div>
            );
            }

    if (documents.length === 0) {
        return (
        <div className="empty-documents">
            <p>No documents yet</p>
            <span>Upload a PDF or TXT file to get started.</span>
        </div>
        );
    }

    return (
        <div>
            {documents.map((document) => (
                <DocumentItem
                    key={document.document_id}
                    document={document}
                    isSelected={selectedDocumentId === document.document_id}
                    onSelect={onDocumentSelect}
                    onDelete={onDocumentDelete}
                />
            ))}
        </div>
    )
}

export default DocumentList;