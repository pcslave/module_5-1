'use client';

import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User, LoginCredentials, RegisterData } from '@/types/auth';
import { loginUser, registerUser, getCurrentUser } from '@/lib/api';

// Token storage key
const TOKEN_KEY = 'auth_token';

// Auth context interface
interface AuthContextType {
  user: User | null;
  loading: boolean;
  isAuthenticated: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => void;
}

// Create context with undefined default
const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Provider props interface
interface AuthProviderProps {
  children: ReactNode;
}

// AuthProvider component
export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  // Computed property for authentication status
  const isAuthenticated = user !== null;

  // Initialize auth state on mount
  useEffect(() => {
    const initializeAuth = async () => {
      const token = localStorage.getItem(TOKEN_KEY);

      if (token) {
        try {
          const userData = await getCurrentUser(token);
          setUser(userData);
        } catch (error) {
          // Token is invalid or expired, remove it
          localStorage.removeItem(TOKEN_KEY);
          setUser(null);
        }
      }

      setLoading(false);
    };

    initializeAuth();
  }, []);

  // Login function
  const login = async (credentials: LoginCredentials): Promise<void> => {
    const authResponse = await loginUser(credentials);

    // Store token in localStorage
    localStorage.setItem(TOKEN_KEY, authResponse.access_token);

    // Get user data
    const userData = await getCurrentUser(authResponse.access_token);
    setUser(userData);
  };

  // Register function
  const register = async (data: RegisterData): Promise<void> => {
    // First register the user
    await registerUser(data);

    // Then login to get the token
    const authResponse = await loginUser({
      email: data.email,
      password: data.password,
    });

    // Store token in localStorage
    localStorage.setItem(TOKEN_KEY, authResponse.access_token);

    // Get user data
    const userData = await getCurrentUser(authResponse.access_token);
    setUser(userData);
  };

  // Logout function
  const logout = (): void => {
    localStorage.removeItem(TOKEN_KEY);
    setUser(null);
  };

  // Context value
  const value: AuthContextType = {
    user,
    loading,
    isAuthenticated,
    login,
    register,
    logout,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

// Custom hook to use auth context
export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);

  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }

  return context;
}
