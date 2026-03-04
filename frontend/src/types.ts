export interface SpeakerRecord {
  company_normalized: string;
  speaker_name: string;
  company_raw: string;
  speaker_title: string;
  conference_name: string;
  conference_year: string;
  session_title: string;
  session_id: string;
  session_type: string;
  session_date: string;
  source_url: string;
  confidence_score: number;
}

export interface ImportResponse {
  count: number;
  records: SpeakerRecord[];
}

export type ImportMode = 'url' | 'file' | 'text';
