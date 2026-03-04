import { ImportResponse } from './types';

const API_BASE = '/api';

export async function importFromUrls(urls: string[]): Promise<ImportResponse> {
  const resp = await fetch(`${API_BASE}/import/url`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ urls }),
  });
  if (!resp.ok) throw new Error(`Import failed: ${resp.statusText}`);
  return resp.json();
}

export async function importFromFile(file: File): Promise<ImportResponse> {
  const form = new FormData();
  form.append('file', file);
  const resp = await fetch(`${API_BASE}/import/file`, {
    method: 'POST',
    body: form,
  });
  if (!resp.ok) throw new Error(`Import failed: ${resp.statusText}`);
  return resp.json();
}

export async function importFromText(text: string): Promise<ImportResponse> {
  const resp = await fetch(`${API_BASE}/import/text`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  if (!resp.ok) throw new Error(`Import failed: ${resp.statusText}`);
  return resp.json();
}

export async function getRecords(params: {
  company?: string;
  conference?: string;
  min_confidence?: number;
  deduplicate?: boolean;
}): Promise<ImportResponse> {
  const query = new URLSearchParams();
  if (params.company) query.set('company', params.company);
  if (params.conference) query.set('conference', params.conference);
  if (params.min_confidence !== undefined) query.set('min_confidence', String(params.min_confidence));
  if (params.deduplicate) query.set('deduplicate', 'true');
  const resp = await fetch(`${API_BASE}/records?${query}`);
  if (!resp.ok) throw new Error(`Fetch failed: ${resp.statusText}`);
  return resp.json();
}

export async function updateRecord(index: number, field: string, value: string): Promise<void> {
  const resp = await fetch(`${API_BASE}/records/${index}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ index, field, value }),
  });
  if (!resp.ok) throw new Error(`Update failed: ${resp.statusText}`);
}

export function exportSpeakersUrl(params: {
  company?: string;
  conference?: string;
  min_confidence?: number;
  deduplicate?: boolean;
}): string {
  const query = new URLSearchParams();
  if (params.company) query.set('company', params.company);
  if (params.conference) query.set('conference', params.conference);
  if (params.min_confidence !== undefined) query.set('min_confidence', String(params.min_confidence));
  if (params.deduplicate !== false) query.set('deduplicate', 'true');
  return `${API_BASE}/export/speakers?${query}`;
}

export function exportCompaniesUrl(params: {
  company?: string;
  conference?: string;
  min_confidence?: number;
  deduplicate?: boolean;
}): string {
  const query = new URLSearchParams();
  if (params.company) query.set('company', params.company);
  if (params.conference) query.set('conference', params.conference);
  if (params.min_confidence !== undefined) query.set('min_confidence', String(params.min_confidence));
  if (params.deduplicate !== false) query.set('deduplicate', 'true');
  return `${API_BASE}/export/companies?${query}`;
}

export async function getAliases(): Promise<Record<string, string>> {
  const resp = await fetch(`${API_BASE}/aliases`);
  if (!resp.ok) throw new Error(`Fetch failed: ${resp.statusText}`);
  const data = await resp.json();
  return data.aliases;
}

export async function updateAliases(aliases: Record<string, string>): Promise<void> {
  const resp = await fetch(`${API_BASE}/aliases`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ aliases }),
  });
  if (!resp.ok) throw new Error(`Update failed: ${resp.statusText}`);
}

export async function renormalize(): Promise<ImportResponse> {
  const resp = await fetch(`${API_BASE}/renormalize`, { method: 'POST' });
  if (!resp.ok) throw new Error(`Renormalize failed: ${resp.statusText}`);
  return resp.json();
}
