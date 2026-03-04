import { useState } from 'react';
import { SpeakerRecord } from '../types';

interface Props {
  records: SpeakerRecord[];
  onCellEdit: (index: number, field: string, value: string) => void;
}

const VISIBLE_COLUMNS: { key: keyof SpeakerRecord; label: string }[] = [
  { key: 'company_normalized', label: 'Company' },
  { key: 'speaker_name', label: 'Speaker' },
  { key: 'speaker_title', label: 'Title' },
  { key: 'session_title', label: 'Session' },
  { key: 'session_type', label: 'Type' },
  { key: 'conference_name', label: 'Conference' },
  { key: 'confidence_score', label: 'Confidence' },
];

export default function PreviewTable({ records, onCellEdit }: Props) {
  const [editingCell, setEditingCell] = useState<{ row: number; col: string } | null>(null);
  const [editValue, setEditValue] = useState('');

  const startEdit = (row: number, col: string, currentValue: string | number) => {
    setEditingCell({ row, col });
    setEditValue(String(currentValue));
  };

  const commitEdit = () => {
    if (editingCell) {
      onCellEdit(editingCell.row, editingCell.col, editValue);
      setEditingCell(null);
    }
  };

  const cancelEdit = () => {
    setEditingCell(null);
  };

  if (records.length === 0) {
    return <div className="empty-state">No records to display</div>;
  }

  return (
    <div className="table-wrapper">
      <table className="preview-table">
        <thead>
          <tr>
            <th>#</th>
            {VISIBLE_COLUMNS.map(col => (
              <th key={col.key}>{col.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {records.map((record, i) => (
            <tr key={i}>
              <td className="row-num">{i + 1}</td>
              {VISIBLE_COLUMNS.map(col => {
                const isEditing = editingCell?.row === i && editingCell?.col === col.key;
                const value = record[col.key];
                return (
                  <td
                    key={col.key}
                    className={`editable-cell ${col.key === 'confidence_score' ? 'confidence-cell' : ''}`}
                    onDoubleClick={() => startEdit(i, col.key, value)}
                  >
                    {isEditing ? (
                      <input
                        className="cell-edit-input"
                        value={editValue}
                        onChange={e => setEditValue(e.target.value)}
                        onBlur={commitEdit}
                        onKeyDown={e => {
                          if (e.key === 'Enter') commitEdit();
                          if (e.key === 'Escape') cancelEdit();
                        }}
                        autoFocus
                      />
                    ) : (
                      <span className="cell-value">
                        {col.key === 'confidence_score'
                          ? (typeof value === 'number' ? value.toFixed(1) : value)
                          : value || '—'}
                      </span>
                    )}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
