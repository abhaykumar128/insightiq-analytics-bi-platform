const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

interface ApiResponse<T> {
  data: T;
  success: boolean;
  message?: string;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const url = `${this.baseUrl}${endpoint}`;
    try {
      const response = await fetch(url, {
        headers: { 'Content-Type': 'application/json', ...options.headers },
        ...options,
      });
      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }
      const data = await response.json();
      return { data, success: true };
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Unknown error';
      return { data: null as T, success: false, message };
    }
  }

  get<T>(endpoint: string) {
    return this.request<T>(endpoint);
  }

  post<T>(endpoint: string, body: unknown) {
    return this.request<T>(endpoint, {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  put<T>(endpoint: string, body: unknown) {
    return this.request<T>(endpoint, {
      method: 'PUT',
      body: JSON.stringify(body),
    });
  }

  delete<T>(endpoint: string) {
    return this.request<T>(endpoint, { method: 'DELETE' });
  }

  async upload<T>(endpoint: string, file: File) {
    const formData = new FormData();
    formData.append('file', file);
    const url = `${this.baseUrl}${endpoint}`;
    const response = await fetch(url, { method: 'POST', body: formData });
    if (!response.ok) {
      throw new Error(`Upload Error: ${response.status}`);
    }
    return response.json() as Promise<T>;
  }
}

export const api = new ApiClient(API_BASE);
