import { useState, useEffect } from 'react';
import { getAliases, updateAliases } from '../api';

interface Props {
  onSave: () => void;
}

export default function AliasEditor({ onSave }: Props) {
  const [aliases, setAliases] = useState<Record<string, string>>({});
  const [newKey, setNewKey] = useState('');
  const [newValue, setNewValue] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    getAliases().then(setAliases).catch(() => {});
  }, []);

  const handleAdd = () => {
    if (newKey.trim() && newValue.trim()) {
      setAliases(prev => ({ ...prev, [newKey.trim()]: newValue.trim() }));
      setNewKey('');
      setNewValue('');
    }
  };

  const handleRemove = (key: string) => {
    setAliases(prev => {
      const next = { ...prev };
      delete next[key];
      return next;
    });
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await updateAliases(aliases);
      await onSave();
    } catch {
      // ignore
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="alias-editor">
      <h3>Company Alias Map</h3>
      <p className="alias-description">
        Map alternate company names to their canonical form. After saving, all records will be re-normalized.
      </p>
      <div className="alias-list">
        {Object.entries(aliases).map(([key, value]) => (
          <div key={key} className="alias-row">
            <span className="alias-key">{key}</span>
            <span className="alias-arrow">&rarr;</span>
            <span className="alias-value">{value}</span>
            <button className="btn-icon" onClick={() => handleRemove(key)} title="Remove">
              &times;
            </button>
          </div>
        ))}
      </div>
      <div className="alias-add-row">
        <input
          type="text"
          value={newKey}
          onChange={e => setNewKey(e.target.value)}
          placeholder="Alias (e.g. FB)"
        />
        <span className="alias-arrow">&rarr;</span>
        <input
          type="text"
          value={newValue}
          onChange={e => setNewValue(e.target.value)}
          placeholder="Canonical (e.g. Meta Platforms)"
        />
        <button className="btn btn-small" onClick={handleAdd}>Add</button>
      </div>
      <button className="btn btn-primary" onClick={handleSave} disabled={saving}>
        {saving ? 'Saving...' : 'Save & Re-normalize'}
      </button>
    </div>
  );
}
