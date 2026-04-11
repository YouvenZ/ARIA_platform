const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

class ApiClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  setToken(token: string | null) {
    this.token = token;
    if (token) {
      if (typeof window !== "undefined") localStorage.setItem("aria_token", token);
    } else {
      if (typeof window !== "undefined") localStorage.removeItem("aria_token");
    }
  }

  getToken(): string | null {
    if (this.token) return this.token;
    if (typeof window !== "undefined") {
      this.token = localStorage.getItem("aria_token");
    }
    return this.token;
  }

  private async request<T>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string>),
    };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const res = await fetch(`${this.baseUrl}${path}`, {
      ...options,
      headers,
    });

    if (!res.ok) {
      if (res.status === 401) {
        // Token expired or invalid — clear auth state
        this.setToken(null);
      }
      const error = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(error.detail || `API Error: ${res.status}`);
    }

    if (res.status === 204) return undefined as T;
    return res.json();
  }

  // Auth
  async register(data: {
    email: string;
    password: string;
    full_name: string;
    role: string;
    specialty?: string;
  }) {
    return this.request<any>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async login(email: string, password: string) {
    const res = await this.request<{
      access_token: string;
      refresh_token: string;
    }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    this.setToken(res.access_token);
    return res;
  }

  async getMe() {
    return this.request<any>("/api/auth/me");
  }

  logout() {
    this.setToken(null);
    if (typeof window !== "undefined") {
      localStorage.removeItem("aria_refresh_token");
    }
  }

  // Users
  async getUser(userId: string) {
    return this.request<any>(`/api/users/${userId}`);
  }

  async updateProfile(data: any) {
    return this.request<any>("/api/users/me", {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  }

  async getMyStats() {
    return this.request<{
      workflow_count: number;
      published_count: number;
      total_stars: number;
      execution_count: number;
    }>("/api/users/me/stats");
  }

  // Workflows
  async listWorkflows(params?: {
    category?: string;
    search?: string;
    page?: number;
    per_page?: number;
  }) {
    const query = new URLSearchParams();
    if (params?.category) query.set("category", params.category);
    if (params?.search) query.set("search", params.search);
    if (params?.page) query.set("page", String(params.page));
    if (params?.per_page) query.set("per_page", String(params.per_page));
    return this.request<PaginatedResponse<any>>(`/api/workflows/?${query}`);
  }

  async getMyWorkflows() {
    return this.request<any[]>("/api/workflows/my");
  }

  async getWorkflow(id: string) {
    return this.request<any>(`/api/workflows/${id}`);
  }

  async createWorkflow(data: any) {
    return this.request<any>("/api/workflows/", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async updateWorkflow(id: string, data: any) {
    return this.request<any>(`/api/workflows/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  }

  async deleteWorkflow(id: string) {
    return this.request<void>(`/api/workflows/${id}`, { method: "DELETE" });
  }

  async forkWorkflow(id: string) {
    return this.request<any>(`/api/workflows/${id}/fork`, { method: "POST" });
  }

  async starWorkflow(id: string) {
    return this.request<{ starred: boolean; star_count: number }>(
      `/api/workflows/${id}/star`,
      { method: "POST" }
    );
  }

  async unstarWorkflow(id: string) {
    return this.request<{ starred: boolean; star_count: number }>(
      `/api/workflows/${id}/star`,
      { method: "DELETE" }
    );
  }

  async checkStar(id: string) {
    return this.request<{ starred: boolean }>(`/api/workflows/${id}/star`);
  }

  async publishWorkflow(id: string) {
    return this.request<any>(`/api/workflows/${id}/publish`, { method: "POST" });
  }

  async unpublishWorkflow(id: string) {
    return this.request<any>(`/api/workflows/${id}/unpublish`, { method: "POST" });
  }

  async getReviews(workflowId: string) {
    return this.request<any[]>(`/api/marketplace/${workflowId}/reviews`);
  }

  async createReview(workflowId: string, data: { rating: number; text?: string }) {
    return this.request<any>(`/api/marketplace/${workflowId}/reviews`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  // Marketplace
  async browseMarketplace(params?: {
    category?: string;
    search?: string;
    sort?: string;
    page?: number;
    per_page?: number;
  }) {
    const query = new URLSearchParams();
    if (params?.category) query.set("category", params.category);
    if (params?.search) query.set("search", params.search);
    if (params?.sort) query.set("sort", params.sort);
    if (params?.page) query.set("page", String(params.page));
    if (params?.per_page) query.set("per_page", String(params.per_page));
    return this.request<PaginatedResponse<any>>(`/api/marketplace/?${query}`);
  }

  async createListing(data: any) {
    return this.request<any>("/api/marketplace/", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  // Executions
  async executeWorkflow(workflowId: string, inputs?: any) {
    return this.request<any>("/api/executions/", {
      method: "POST",
      body: JSON.stringify({ workflow_id: workflowId, inputs }),
    });
  }

  async listExecutions(params?: { workflow_id?: string; status?: string; page?: number; per_page?: number }) {
    const query = new URLSearchParams();
    if (params?.workflow_id) query.set("workflow_id", params.workflow_id);
    if (params?.status) query.set("status", params.status);
    if (params?.page) query.set("page", String(params.page));
    if (params?.per_page) query.set("per_page", String(params.per_page));
    return this.request<PaginatedResponse<any>>(`/api/executions/?${query}`);
  }

  async getExecution(id: string) {
    return this.request<any>(`/api/executions/${id}`);
  }

  // Specialties
  async getSpecialties() {
    return this.request<any[]>("/api/specialties");
  }

  // Health
  async healthCheck() {
    return this.request<any>("/api/health");
  }
}

export const api = new ApiClient(API_URL);
