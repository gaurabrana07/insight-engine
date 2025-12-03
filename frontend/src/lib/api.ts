import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface UploadResponse {
  session_id: string;
  job_id: string;
  filename: string;
  status: string;
  summary: {
    rows: number;
    columns: number;
    quality_score: number;
    date_column: string | null;
    metrics: string[];
    dimensions: string[];
  };
}

export interface GenerateRequest {
  story_type: 'growth' | 'risk' | 'optimization';
  output_name?: string;
}

export interface Insight {
  narrative: string;
  evidence: string;
  confidence: number;
  impact: string;
  action?: string;
  type?: string;
  metric?: string;
}

export interface KPI {
  name: string;
  value: number | string;
  trend: number;
  change: number;
  description?: string;
}

export interface Anomaly {
  metric: string;
  description: string;
  severity: string;
  value: number;
}

export interface Story {
  type: string;
  title: string;
  summary: string;
}

export interface GenerateResponse {
  session_id: string;
  job_id: string;
  status: string;
  timing: Record<string, number>;
  story: Story;
  insights: Insight[];
  kpis: KPI[];
  anomalies: Anomaly[];
  download_urls: {
    pptx: string;
    pdf: string;
    evidence: string;
  };
}

export interface JobStatus {
  job_id: string;
  status: string;
  filename?: string;
  created_at?: string;
  summary?: Record<string, unknown>;
  result?: {
    pptx_path: string;
    pdf_path?: string;
    evidence_path: string;
    timing: Record<string, number>;
    insights_count: number;
    charts_count: number;
  };
  error?: string;
}

// API wrapper with methods
export const api = {
  // Upload file
  async uploadFile(file: File): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await apiClient.post<UploadResponse>('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  // Generate report
  async generateReport(sessionId: string, storyType: string): Promise<GenerateResponse> {
    const response = await apiClient.post<GenerateResponse>(`/generate/${sessionId}`, {
      story_type: storyType,
    });
    return response.data;
  },

  // Regenerate with different story
  async regenerateStory(jobId: string, storyType: string): Promise<GenerateResponse> {
    const response = await apiClient.post<GenerateResponse>('/regenerate', {
      job_id: jobId,
      story_type: storyType,
    });
    return response.data;
  },

  // Get job status
  async getJobStatus(jobId: string): Promise<JobStatus> {
    const response = await apiClient.get<JobStatus>(`/job/${jobId}`);
    return response.data;
  },

  // List all jobs
  async listJobs(): Promise<{ jobs: JobStatus[] }> {
    const response = await apiClient.get('/jobs');
    return response.data;
  },

  // Delete job
  async deleteJob(jobId: string): Promise<void> {
    await apiClient.delete(`/job/${jobId}`);
  },

  // Check if sample data is available
  async checkSampleData(): Promise<{ available: boolean; path?: string; message: string }> {
    const response = await apiClient.get('/sample-data');
    return response.data;
  },

  // Download file
  async downloadFile(sessionId: string, fileType: 'pptx' | 'pdf' | 'json'): Promise<Blob> {
    const endpoint = fileType === 'json' ? 'evidence' : fileType;
    const response = await apiClient.get(`/download/${sessionId}/${endpoint}`, {
      responseType: 'blob',
    });
    return response.data;
  },

  // Get download URL
  getDownloadUrl(jobId: string, fileType: 'pptx' | 'pdf' | 'evidence'): string {
    return `${API_BASE}/download/${jobId}/${fileType}`;
  },

  // Health check
  async healthCheck(): Promise<{ status: string; service: string; version: string }> {
    const response = await apiClient.get('/');
    return response.data;
  },
};

// Also export legacy functions for backwards compatibility
export const uploadFile = api.uploadFile.bind(api);
export const generateReport = api.generateReport.bind(api);
export const regenerateStory = api.regenerateStory.bind(api);
export const getJobStatus = api.getJobStatus.bind(api);
export const listJobs = api.listJobs.bind(api);
export const deleteJob = api.deleteJob.bind(api);
export const checkSampleData = api.checkSampleData.bind(api);
export const getDownloadUrl = api.getDownloadUrl.bind(api);
export const healthCheck = api.healthCheck.bind(api);
