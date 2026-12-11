import type { Document } from "../types";
import { useState } from "react";

interface DocumentItemProps {
  document: Document;
  isSelected: boolean;
  onSelect: (documentId: string) => void;
  onDelete: (documentId: string) => Promise<void>;
}

function DocumentItem({
  document,
  isSelected,
  onSelect,
  onDelete,
}: DocumentItemProps) {

  const [isDeleting, setIsDeleting] = useState(false);

  return (
    <div
      className={`document-card ${isSelected ? "selected" : ""}`}
      onClick={() => onSelect(document.document_id)}
    >
      <div className="document-card-header">
        <div className="document-icon">📄</div>
        <div className="document-info">
          <h3>{document.filename}</h3>
          <p className="document-meta">{document.chunks_count} chunks</p>
        </div>

        <button
          type="button"
          className="btn btn-danger"
          disabled={isDeleting}
          onClick= {async (event) => {
            event.stopPropagation();
            setIsDeleting(true)
            try{
                if (window.confirm("Are you sure you want to delete this document?")){
                    await onDelete(document.document_id);
                }
            }finally{
                setIsDeleting(false)
            }
          }}
        >
          {isDeleting ? "Deleting..." : "Delete"}
        </button>
      </div>

      <div className="document-status">{document.status}</div>
    </div>
  );
}

export default DocumentItem;
