import { useState, useRef } from 'react';
import { ImportMode } from '../types';

interface Props {
  onImport: (mode: ImportMode, data: string | File) => void;
  loading: boolean;
}

export default function ImportForm({ onImport, loading }: Props) {
  const [mode, setMode] = useState<ImportMode>('url');
  const [urlInput, setUrlInput] = useState('https://www.nvidia.com/gtc/session-catalog/');
  const [textInput, setTextInput] = useState('');
  const fileRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (mode === 'url') {
      onImport('url', urlInput);
    } else if (mode === 'file') {
      const file = fileRef.current?.files?.[0];
      if (file) onImport('file', file);
    } else {
      onImport('text', textInput);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="import-form">
      <div className="mode-tabs">
        <button
          type="button"
          className={`tab ${mode === 'url' ? 'active' : ''}`}
          onClick={() => setMode('url')}
        >
          URL
        </button>
        <button
          type="button"
          className={`tab ${mode === 'file' ? 'active' : ''}`}
          onClick={() => setMode('file')}
        >
          Upload File
        </button>
        <button
          type="button"
          className={`tab ${mode === 'text' ? 'active' : ''}`}
          onClick={() => setMode('text')}
        >
          Paste Text
        </button>
      </div>

      <div className="mode-content">
        {mode === 'url' && (
          <div className="input-group">
            <label>Paste one or more URLs (one per line):</label>
            <textarea
              value={urlInput}
              onChange={e => setUrlInput(e.target.value)}
              rows={3}
              placeholder="https://www.nvidia.com/gtc/session-catalog/"
            />
            <small className="hint">Supports NVIDIA GTC Session Catalog URLs</small>
          </div>
        )}

        {mode === 'file' && (
          <div className="input-group">
            <label>Upload a .csv, .xlsx, or .txt file:</label>
            <input
              type="file"
              ref={fileRef}
              accept=".csv,.xlsx,.txt,.tsv"
            />
          </div>
        )}

        {mode === 'text' && (
          <div className="input-group">
            <label>Paste raw text (speaker listings, etc.):</label>
            <textarea
              value={textInput}
              onChange={e => setTextInput(e.target.value)}
              rows={6}
              placeholder={`Jane Doe - VP of Engineering, NVIDIA\nJohn Smith (Google)\nAlice | Senior Engineer | Meta`}
            />
          </div>
        )}
      </div>

      <button type="submit" className="btn btn-primary" disabled={loading}>
        {loading ? 'Importing...' : 'Import'}
      </button>
    </form>
  );
}
