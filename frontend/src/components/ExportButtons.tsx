import { exportSpeakersUrl, exportCompaniesUrl } from '../api';

interface Props {
  params: {
    company?: string;
    conference?: string;
    min_confidence?: number;
    deduplicate?: boolean;
  };
}

export default function ExportButtons({ params }: Props) {
  return (
    <div className="export-buttons">
      <a
        href={exportSpeakersUrl(params)}
        className="btn btn-export"
        download="speakers.csv"
      >
        Download Speakers CSV
      </a>
      <a
        href={exportCompaniesUrl(params)}
        className="btn btn-export"
        download="companies.csv"
      >
        Download Companies CSV
      </a>
    </div>
  );
}
