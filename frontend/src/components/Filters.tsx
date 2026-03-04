interface Props {
  companyFilter: string;
  setCompanyFilter: (v: string) => void;
  conferenceFilter: string;
  setConferenceFilter: (v: string) => void;
  confidenceFilter: number;
  setConfidenceFilter: (v: number) => void;
  deduplicate: boolean;
  setDeduplicate: (v: boolean) => void;
  onApply: () => void;
}

export default function Filters({
  companyFilter,
  setCompanyFilter,
  conferenceFilter,
  setConferenceFilter,
  confidenceFilter,
  setConfidenceFilter,
  deduplicate,
  setDeduplicate,
  onApply,
}: Props) {
  return (
    <div className="filters">
      <div className="filter-group">
        <label>Company</label>
        <input
          type="text"
          value={companyFilter}
          onChange={e => setCompanyFilter(e.target.value)}
          placeholder="Filter by company..."
        />
      </div>
      <div className="filter-group">
        <label>Conference</label>
        <input
          type="text"
          value={conferenceFilter}
          onChange={e => setConferenceFilter(e.target.value)}
          placeholder="Filter by conference..."
        />
      </div>
      <div className="filter-group">
        <label>Min Confidence: {confidenceFilter.toFixed(1)}</label>
        <input
          type="range"
          min="0"
          max="1"
          step="0.1"
          value={confidenceFilter}
          onChange={e => setConfidenceFilter(parseFloat(e.target.value))}
        />
      </div>
      <div className="filter-group">
        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={deduplicate}
            onChange={e => setDeduplicate(e.target.checked)}
          />
          Deduplicate speakers
        </label>
      </div>
      <button className="btn btn-secondary" onClick={onApply}>
        Apply Filters (Server)
      </button>
    </div>
  );
}
