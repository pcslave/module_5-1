import { registerUser, loginUser, getCurrentUser, ApiError } from '@/lib/api';

// Mock fetch globally
const mockFetch = jest.fn();
global.fetch = mockFetch;

describe('API Client', () => {
  beforeEach(() => {
    mockFetch.mockClear();
  });

  describe('registerUser', () => {
    it('should call register API with correct parameters', async () => {
      const mockUser = {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        created_at: '2024-01-01T00:00:00Z',
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockUser,
      });

      const result = await registerUser({
        username: 'testuser',
        email: 'test@example.com',
        password: 'password123',
      });

      expect(mockFetch).toHaveBeenCalledWith('/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          username: 'testuser',
          email: 'test@example.com',
          password: 'password123',
        }),
      });
      expect(result).toEqual(mockUser);
    });

    it('should throw ApiError when registration fails', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: async () => ({ detail: 'Email already registered' }),
      });

      await expect(
        registerUser({
          username: 'testuser',
          email: 'existing@example.com',
          password: 'password123',
        })
      ).rejects.toThrow(ApiError);
    });

    it('should include error message from API response', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: async () => ({ detail: 'Email already registered' }),
      });

      await expect(
        registerUser({
          username: 'testuser',
          email: 'existing@example.com',
          password: 'password123',
        })
      ).rejects.toThrow('Email already registered');
    });

    it('should handle error response without detail field', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 500,
        json: async () => ({}),
      });

      await expect(
        registerUser({
          username: 'testuser',
          email: 'test@example.com',
          password: 'password123',
        })
      ).rejects.toThrow('An error occurred');
    });
  });

  describe('loginUser', () => {
    it('should call login API with correct parameters', async () => {
      const mockAuthResponse = {
        access_token: 'mock-token-123',
        token_type: 'bearer',
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockAuthResponse,
      });

      const result = await loginUser({
        email: 'test@example.com',
        password: 'password123',
      });

      expect(mockFetch).toHaveBeenCalledWith('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: 'test@example.com',
          password: 'password123',
        }),
      });
      expect(result).toEqual(mockAuthResponse);
    });

    it('should throw ApiError when login fails with invalid credentials', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Invalid email or password' }),
      });

      await expect(
        loginUser({
          email: 'wrong@example.com',
          password: 'wrongpassword',
        })
      ).rejects.toThrow(ApiError);
    });

    it('should include error message from login failure', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Invalid email or password' }),
      });

      await expect(
        loginUser({
          email: 'wrong@example.com',
          password: 'wrongpassword',
        })
      ).rejects.toThrow('Invalid email or password');
    });

    it('should handle network error during login', async () => {
      mockFetch.mockRejectedValueOnce(new Error('Network error'));

      await expect(
        loginUser({
          email: 'test@example.com',
          password: 'password123',
        })
      ).rejects.toThrow('Network error');
    });
  });

  describe('getCurrentUser', () => {
    it('should call user info API with Bearer token', async () => {
      const mockUser = {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        created_at: '2024-01-01T00:00:00Z',
      };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockUser,
      });

      const result = await getCurrentUser('mock-token-123');

      expect(mockFetch).toHaveBeenCalledWith('/api/auth/me', {
        method: 'GET',
        headers: {
          Authorization: 'Bearer mock-token-123',
          'Content-Type': 'application/json',
        },
      });
      expect(result).toEqual(mockUser);
    });

    it('should throw ApiError when token is invalid or expired', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Token has expired' }),
      });

      await expect(getCurrentUser('expired-token')).rejects.toThrow(ApiError);
    });

    it('should include error message when token is invalid', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Token has expired' }),
      });

      await expect(getCurrentUser('expired-token')).rejects.toThrow('Token has expired');
    });

    it('should handle error response with message field', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 403,
        json: async () => ({ message: 'Access denied' }),
      });

      await expect(getCurrentUser('invalid-token')).rejects.toThrow('Access denied');
    });
  });
});
