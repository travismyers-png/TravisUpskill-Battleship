import { useState, useCallback } from 'react';
import { SpeakerRecord, ImportMode } from './types';
import {
  importFromUrls,
  importFromFile,
  importFromText,
  getRecords,
  updateRecord,
  exportSpeakersUrl,
  exportCompaniesUrl,
  getAliases,
  updateAliases,
  renormalize,
} from './api';
import ImportForm from './components/ImportForm';
import PreviewTable from './components/PreviewTable';
import Filters from './components/Filters';
import ExportButtons from './components/ExportButtons';
import AliasEditor from './components/AliasEditor';

function App() {
  const [records, setRecords] = useState<SpeakerRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [companyFilter, setCompanyFilter] = useState('');
  const [conferenceFilter, setConferenceFilter] = useState('');
  const [confidenceFilter, setConfidenceFilter] = useState(0);
  const [deduplicate, setDeduplicate] = useState(true);
  const [showAliases, setShowAliases] = useState(false);

  const handleImport = useCallback(async (mode: ImportMode, data: string | File) => {
    setLoading(true);
    setError(null);
    try {
      let result;
      if (mode === 'url') {
        const urls = (data as string).split('\n').map(u => u.trim()).filter(Boolean);
        result = await importFromUrls(urls);
      } else if (mode === 'file') {
        result = await importFromFile(data as File);
      } else {
        result = await importFromText(data as string);
      }
      setRecords(result.records);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Import failed');
    } finally {
      setLoading(false);
    }
  }, []);

  const handleCellEdit = useCallback(async (index: number, field: string, value: string) => {
    try {
      await updateRecord(index, field, value);
      setRecords(prev => {
        const updated = [...prev];
        const rec = { ...updated[index], [field]: field === 'confidence_score' ? parseFloat(value) : value };
        if (field === 'company_raw') {
          // Server re-normalizes; refresh
          getRecords({}).then(r => setRecords(r.records));
        }
        updated[index] = rec;
        return updated;
      });
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Update failed');
    }
  }, []);

  const handleApplyFilters = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await getRecords({
        company: companyFilter || undefined,
        conference: conferenceFilter || undefined,
        min_confidence: confidenceFilter > 0 ? confidenceFilter : undefined,
        deduplicate,
      });
      setRecords(result.records);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Filter failed');
    } finally {
      setLoading(false);
    }
  }, [companyFilter, conferenceFilter, confidenceFilter, deduplicate]);

  const exportParams = {
    company: companyFilter || undefined,
    conference: conferenceFilter || undefined,
    min_confidence: confidenceFilter > 0 ? confidenceFilter : undefined,
    deduplicate,
  };

  const filteredRecords = records.filter(r => {
    if (companyFilter && !r.company_normalized.toLowerCase().includes(companyFilter.toLowerCase()) &&
        !r.company_raw.toLowerCase().includes(companyFilter.toLowerCase())) return false;
    if (conferenceFilter && !r.conference_name.toLowerCase().includes(conferenceFilter.toLowerCase())) return false;
    if (confidenceFilter > 0 && r.confidence_score < confidenceFilter) return false;
    return true;
  });

  return (
    <div className="app">
      <header className="app-header">
        <h1>Conference Speaker CSV Tool</h1>
        <p className="subtitle">Turn conference speaker catalogs into organized CSVs grouped by company</p>
      </header>

      <main className="app-main">
        <section className="import-section">
          <ImportForm onImport={handleImport} loading={loading} />
        </section>

        {error && (
          <div className="error-banner">
            <span>{error}</span>
            <button onClick={() => setError(null)}>&times;</button>
          </div>
        )}

        {records.length > 0 && (
          <>
            <section className="controls-section">
              <Filters
                companyFilter={companyFilter}
                setCompanyFilter={setCompanyFilter}
                conferenceFilter={conferenceFilter}
                setConferenceFilter={setConferenceFilter}
                confidenceFilter={confidenceFilter}
                setConfidenceFilter={setConfidenceFilter}
                deduplicate={deduplicate}
                setDeduplicate={setDeduplicate}
                onApply={handleApplyFilters}
              />
              <div className="controls-row">
                <ExportButtons params={exportParams} />
                <button className="btn btn-secondary" onClick={() => setShowAliases(!showAliases)}>
                  {showAliases ? 'Hide' : 'Edit'} Company Aliases
                </button>
              </div>
            </section>

            {showAliases && (
              <section className="alias-section">
                <AliasEditor
                  onSave={async () => {
                    const result = await renormalize();
                    setRecords(result.records);
                  }}
                />
              </section>
            )}

            <section className="table-section">
              <div className="record-count">
                Showing {filteredRecords.length} of {records.length} records
              </div>
              <PreviewTable records={filteredRecords} onCellEdit={handleCellEdit} />
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
