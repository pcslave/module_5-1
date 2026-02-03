import { render, screen, waitFor, act } from '@testing-library/react';
import { AuthProvider, useAuth } from '@/contexts/AuthContext';
import * as api from '@/lib/api';

// Mock the API module
jest.mock('@/lib/api', () => ({
  loginUser: jest.fn(),
  registerUser: jest.fn(),
  getCurrentUser: jest.fn(),
}));

// Test component that exposes the auth context
function TestConsumer({ onRender }: { onRender?: (auth: ReturnType<typeof useAuth>) => void }) {
  const auth = useAuth();
  if (onRender) {
    onRender(auth);
  }
  return (
    <div>
      <span data-testid="user">{auth.user?.username || 'no-user'}</span>
      <span data-testid="loading">{auth.loading.toString()}</span>
      <span data-testid="authenticated">{auth.isAuthenticated.toString()}</span>
    </div>
  );
}

// Component that renders outside of provider
function OutsideProviderComponent() {
  try {
    useAuth();
    return <div>No error thrown</div>;
  } catch (error) {
    if (error instanceof Error) {
      return <div data-testid="error">{error.message}</div>;
    }
    return <div>Unknown error</div>;
  }
}

describe('AuthContext', () => {
  const mockUser = {
    id: 1,
    username: 'testuser',
    email: 'test@example.com',
    created_at: '2024-01-01T00:00:00Z',
  };

  const mockAuthResponse = {
    access_token: 'mock-token-123',
    token_type: 'bearer',
  };

  beforeEach(() => {
    jest.clearAllMocks();
    (api.getCurrentUser as jest.Mock).mockRejectedValue(new Error('No token'));
    (window.localStorage.getItem as jest.Mock).mockReturnValue(null);
  });

  describe('AuthProvider', () => {
    it('should render children', async () => {
      render(
        <AuthProvider>
          <div data-testid="child">Child Content</div>
        </AuthProvider>
      );

      expect(screen.getByTestId('child')).toHaveTextContent('Child Content');
    });

    it('should provide initial loading state', async () => {
      render(
        <AuthProvider>
          <TestConsumer />
        </AuthProvider>
      );

      // Wait for loading to complete
      await waitFor(() => {
        expect(screen.getByTestId('loading')).toHaveTextContent('false');
      });
    });

    it('should restore user from localStorage token on mount', async () => {
      (window.localStorage.getItem as jest.Mock).mockReturnValue('stored-token');
      (api.getCurrentUser as jest.Mock).mockResolvedValue(mockUser);

      render(
        <AuthProvider>
          <TestConsumer />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('user')).toHaveTextContent('testuser');
        expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
      });

      expect(api.getCurrentUser).toHaveBeenCalledWith('stored-token');
    });

    it('should clear invalid token from localStorage on mount', async () => {
      (window.localStorage.getItem as jest.Mock).mockReturnValue('invalid-token');
      (api.getCurrentUser as jest.Mock).mockRejectedValue(new Error('Invalid token'));

      render(
        <AuthProvider>
          <TestConsumer />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('loading')).toHaveTextContent('false');
      });

      expect(window.localStorage.removeItem).toHaveBeenCalledWith('auth_token');
    });
  });

  describe('useAuth hook', () => {
    it('should return context values', async () => {
      let capturedAuth: ReturnType<typeof useAuth> | null = null;

      render(
        <AuthProvider>
          <TestConsumer onRender={(auth) => { capturedAuth = auth; }} />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(capturedAuth).not.toBeNull();
      });

      expect(capturedAuth).toHaveProperty('user');
      expect(capturedAuth).toHaveProperty('loading');
      expect(capturedAuth).toHaveProperty('isAuthenticated');
      expect(capturedAuth).toHaveProperty('login');
      expect(capturedAuth).toHaveProperty('register');
      expect(capturedAuth).toHaveProperty('logout');
    });

    it('should throw error when used outside of AuthProvider', () => {
      // Suppress console.error for this test
      const consoleSpy = jest.spyOn(console, 'error').mockImplementation(() => {});

      render(<OutsideProviderComponent />);

      expect(screen.getByTestId('error')).toHaveTextContent(
        'useAuth must be used within an AuthProvider'
      );

      consoleSpy.mockRestore();
    });
  });

  describe('login function', () => {
    it('should store token in localStorage', async () => {
      (api.loginUser as jest.Mock).mockResolvedValue(mockAuthResponse);
      (api.getCurrentUser as jest.Mock).mockResolvedValue(mockUser);

      let capturedAuth: ReturnType<typeof useAuth> | null = null;

      render(
        <AuthProvider>
          <TestConsumer onRender={(auth) => { capturedAuth = auth; }} />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(capturedAuth).not.toBeNull();
        expect(capturedAuth?.loading).toBe(false);
      });

      await act(async () => {
        await capturedAuth?.login({
          email: 'test@example.com',
          password: 'password123',
        });
      });

      expect(window.localStorage.setItem).toHaveBeenCalledWith('auth_token', 'mock-token-123');
    });

    it('should set user state after login', async () => {
      (api.loginUser as jest.Mock).mockResolvedValue(mockAuthResponse);
      (api.getCurrentUser as jest.Mock).mockResolvedValue(mockUser);

      let capturedAuth: ReturnType<typeof useAuth> | null = null;

      render(
        <AuthProvider>
          <TestConsumer onRender={(auth) => { capturedAuth = auth; }} />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(capturedAuth?.loading).toBe(false);
      });

      await act(async () => {
        await capturedAuth?.login({
          email: 'test@example.com',
          password: 'password123',
        });
      });

      await waitFor(() => {
        expect(screen.getByTestId('user')).toHaveTextContent('testuser');
        expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
      });
    });
  });

  describe('register function', () => {
    it('should perform auto-login after registration', async () => {
      (api.registerUser as jest.Mock).mockResolvedValue(mockUser);
      (api.loginUser as jest.Mock).mockResolvedValue(mockAuthResponse);
      (api.getCurrentUser as jest.Mock).mockResolvedValue(mockUser);

      let capturedAuth: ReturnType<typeof useAuth> | null = null;

      render(
        <AuthProvider>
          <TestConsumer onRender={(auth) => { capturedAuth = auth; }} />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(capturedAuth?.loading).toBe(false);
      });

      await act(async () => {
        await capturedAuth?.register({
          username: 'testuser',
          email: 'test@example.com',
          password: 'password123',
        });
      });

      // Verify registerUser was called
      expect(api.registerUser).toHaveBeenCalledWith({
        username: 'testuser',
        email: 'test@example.com',
        password: 'password123',
      });

      // Verify loginUser was called for auto-login
      expect(api.loginUser).toHaveBeenCalledWith({
        email: 'test@example.com',
        password: 'password123',
      });

      // Verify token was stored
      expect(window.localStorage.setItem).toHaveBeenCalledWith('auth_token', 'mock-token-123');

      // Verify user state is set
      await waitFor(() => {
        expect(screen.getByTestId('user')).toHaveTextContent('testuser');
      });
    });
  });

  describe('logout function', () => {
    it('should remove token from localStorage', async () => {
      (window.localStorage.getItem as jest.Mock).mockReturnValue('stored-token');
      (api.getCurrentUser as jest.Mock).mockResolvedValue(mockUser);

      let capturedAuth: ReturnType<typeof useAuth> | null = null;

      render(
        <AuthProvider>
          <TestConsumer onRender={(auth) => { capturedAuth = auth; }} />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('user')).toHaveTextContent('testuser');
      });

      act(() => {
        capturedAuth?.logout();
      });

      expect(window.localStorage.removeItem).toHaveBeenCalledWith('auth_token');
    });

    it('should set user state to null', async () => {
      (window.localStorage.getItem as jest.Mock).mockReturnValue('stored-token');
      (api.getCurrentUser as jest.Mock).mockResolvedValue(mockUser);

      let capturedAuth: ReturnType<typeof useAuth> | null = null;

      render(
        <AuthProvider>
          <TestConsumer onRender={(auth) => { capturedAuth = auth; }} />
        </AuthProvider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
      });

      act(() => {
        capturedAuth?.logout();
      });

      await waitFor(() => {
        expect(screen.getByTestId('user')).toHaveTextContent('no-user');
        expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
      });
    });
  });
});
