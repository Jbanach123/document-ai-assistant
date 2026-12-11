import { useState, useRef, type ChangeEvent } from "react";
import { uploadDocument } from "../services/api";

interface FileUploadProps {
  onFileSelect: (file: File | null) => void;
  onUploadSuccess: () => Promise<void>;
}

function FileUpload({ onFileSelect, onUploadSuccess }: FileUploadProps) {

  // Componnent state
  const [isUploading, setIsUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const validateFile = (file: File | null): boolean => {
    
    if (!file) return false;

    setError(null);
    setSelectedFile(null);
    onFileSelect(null);
    setSuccess(null)

    const allowedExtensions = [".pdf", ".txt"];
    const fileExtension = file.name
      .substring(file.name.lastIndexOf("."))
      .toLowerCase();

    if (!allowedExtensions.includes(fileExtension)) {
      setError("Only PDF and TXT files are supported.");
      return false;
    }

    const MAX_FILE_SIZE = 10 * 1024 * 1024;

    if (file.size > MAX_FILE_SIZE) {
      setError("File size cannot exceed 10 MB.");
      return false;
    }

    setSelectedFile(file);
    onFileSelect(file);

    return true;
  };

  // Handles file selection and updates the parent component
  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] || null;

    const isValid = validateFile(file);

    if (!isValid) {
        event.target.value = "";
    }
  };

  // Sends selected file to the backend
  const handleUpload = async () => {
    
    if (!selectedFile || isUploading) return;

    try {

      setError(null);
      setSuccess(null);

      setIsUploading(true);

      await uploadDocument(selectedFile);
      await onUploadSuccess();

      setSelectedFile(null)
      onFileSelect(null)
      setSuccess("File uploaded successfully")

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (error) {
      console.error("Error uploading file:", error);
      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError("Something went wrong");
      }
    } finally {
      setIsUploading(false);
      setIsDragging(false);

    }
  };

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    if (isUploading) return;

    event.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (event: React.DragEvent<HTMLDivElement>) => {
      if (isUploading) return;

      event.preventDefault();
      setIsDragging(false);
  };

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
      event.preventDefault();

      if (isUploading) return;

      setIsDragging(false);

      const file = event.dataTransfer.files[0];

      validateFile(file);

  };

  return (
    <div 
      className={`upload-area ${isDragging ? "dragging" : ""}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
       <div className="upload-icon">📄</div>

      <p className="upload-title">
        Drag and drop your file here
      </p>

      <p className="upload-subtitle">
        PDF or TXT · Max 10 MB
      </p>

      <label htmlFor="file-upload" className="choose-file-btn">
        Choose file
      </label>

      <input 
        ref={fileInputRef}
        id="file-upload"
        className="file-input"
        type="file" 
        accept=".pdf,.txt" 
        onChange={handleFileChange} 
        disabled={isUploading}
      />

      {selectedFile && (
        <div className="selected-file">
          <span>{selectedFile.name}</span>
          <button
            className="btn btn-primary"
            disabled={isUploading}
            onClick={handleUpload}
          >
            {isUploading ? (
              <>
                <span className="upload-spinner"></span>
                Uploading...
              </>
            ) : (
              "Upload"
            )}
          </button>
        </div>
      )}

    {error && <p className="upload-error">{error}</p>}
    {success && <p className="upload-success">{success}</p>}
    </div>
  );
}

export default FileUpload;
