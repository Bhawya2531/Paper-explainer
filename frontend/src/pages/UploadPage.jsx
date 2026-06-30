import { useCallback, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { uploadPaper, getErrorMessage } from "../api";
import ErrorBanner from "../components/ErrorBanner";
import Spinner from "../components/Spinner";

const MAX_SIZE_MB = 20;

export default function UploadPage() {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState("");
  const [fileName, setFileName] = useState("");
  const inputRef = useRef(null);
  const navigate = useNavigate();

  const handleFile = useCallback(
    async (file) => {
      if (!file) return;
      setError("");

      if (!file.name.toLowerCase().endsWith(".pdf")) {
        setError("Only PDF files are accepted. Please choose a .pdf file.");
        return;
      }
      if (file.size > MAX_SIZE_MB * 1024 * 1024) {
        setError(`File is too large. Maximum allowed size is ${MAX_SIZE_MB} MB.`);
        return;
      }

      setFileName(file.name);
      setIsUploading(true);
      setProgress(0);

      try {
        const result = await uploadPaper(file, (evt) => {
          if (evt.total) {
            setProgress(Math.round((evt.loaded / evt.total) * 100));
          }
        });
        navigate(`/paper/${result.paper_id}`);
      } catch (err) {
        setError(getErrorMessage(err));
        setIsUploading(false);
      }
    },
    [navigate]
  );

  const onDrop = useCallback(
    (e) => {
      e.preventDefault();
      setIsDragging(false);
      const file = e.dataTransfer.files?.[0];
      handleFile(file);
    },
    [handleFile]
  );

  return (
    <div className="mx-auto flex min-h-screen max-w-3xl flex-col items-center justify-center px-6 py-16">
      <div className="mb-10 text-center">
        <p className="mb-2 text-xs font-medium uppercase tracking-[0.2em] text-[#9a3412]">
          Research, decoded
        </p>
        <h1 className="font-serif text-4xl font-semibold text-[#2b2118] sm:text-5xl">
          The Paper Explainer
        </h1>
        <p className="mx-auto mt-3 max-w-md text-[#6b5d4f]">
          Drop in a research paper and get a summary, methodology, flashcards,
          a quiz, and a presentation — generated in one pass.
        </p>
      </div>

      {isUploading ? (
        <div className="w-full rounded-2xl border border-[#e4d9c5] bg-white px-8 py-10 shadow-sm">
          <Spinner label={`Extracting text from "${fileName}"…`} />
          <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-[#f1e9da]">
            <div
              className="h-full bg-[#9a3412] transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      ) : (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={onDrop}
          onClick={() => inputRef.current?.click()}
          className={`flex w-full cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-8 py-16 text-center transition-colors ${
            isDragging
              ? "border-[#9a3412] bg-[#fbeee4]"
              : "border-[#e4d9c5] bg-white hover:border-[#cdb89a]"
          }`}
        >
          <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-[#f1e9da] text-2xl">
            📄
          </div>
          <p className="font-medium text-[#2b2118]">
            Drag and drop a PDF here, or click to browse
          </p>
          <p className="mt-1 text-sm text-[#9a8b78]">
            PDF only · Max {MAX_SIZE_MB} MB · Must contain selectable text
          </p>
          <input
            ref={inputRef}
            type="file"
            accept="application/pdf,.pdf"
            className="hidden"
            onChange={(e) => handleFile(e.target.files?.[0])}
          />
        </div>
      )}

      {error && (
        <div className="mt-4 w-full">
          <ErrorBanner message={error} onDismiss={() => setError("")} />
        </div>
      )}

      <p className="mt-10 text-xs text-[#9a8b78]">
        Scanned (image-only) PDFs and password-protected PDFs are not supported.
      </p>
    </div>
  );
}
