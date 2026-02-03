// User interface representing a user in the system
export interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
}

// Credentials for user login
export interface LoginCredentials {
  email: string;
  password: string;
}

// Data required for user registration
export interface RegisterData {
  username: string;
  email: string;
  password: string;
}

// Response from authentication endpoints (login)
export interface AuthResponse {
  access_token: string;
  token_type: string;
}
