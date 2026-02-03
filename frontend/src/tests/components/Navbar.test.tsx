import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Navbar from '@/components/layout/Navbar';
import { useAuth } from '@/contexts/AuthContext';

// Mock the AuthContext
jest.mock('@/contexts/AuthContext', () => ({
  useAuth: jest.fn(),
}));

// Mock useRouter
const mockPush = jest.fn();
jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: mockPush,
    replace: jest.fn(),
    prefetch: jest.fn(),
  }),
}));

describe('Navbar', () => {
  const mockLogout = jest.fn();
  const mockUser = {
    id: 1,
    username: 'testuser',
    email: 'test@example.com',
    created_at: '2024-01-01T00:00:00Z',
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('Rendering', () => {
    it('should render the navbar', () => {
      (useAuth as jest.Mock).mockReturnValue({
        user: null,
        isAuthenticated: false,
        logout: mockLogout,
      });

      render(<Navbar />);

      expect(screen.getByRole('navigation')).toBeInTheDocument();
    });

    it('should display logo/title', () => {
      (useAuth as jest.Mock).mockReturnValue({
        user: null,
        isAuthenticated: false,
        logout: mockLogout,
      });

      render(<Navbar />);

      expect(screen.getByText(/module 5 app/i)).toBeInTheDocument();
    });

    it('should have logo link to home page', () => {
      (useAuth as jest.Mock).mockReturnValue({
        user: null,
        isAuthenticated: false,
        logout: mockLogout,
      });

      render(<Navbar />);

      const logoLink = screen.getByRole('link', { name: /module 5 app/i });
      expect(logoLink).toHaveAttribute('href', '/');
    });
  });

  describe('Logged out state', () => {
    beforeEach(() => {
      (useAuth as jest.Mock).mockReturnValue({
        user: null,
        isAuthenticated: false,
        logout: mockLogout,
      });
    });

    it('should display Login link', () => {
      render(<Navbar />);

      const loginLink = screen.getByRole('link', { name: /login/i });
      expect(loginLink).toBeInTheDocument();
      expect(loginLink).toHaveAttribute('href', '/login');
    });

    it('should display Register link', () => {
      render(<Navbar />);

      const registerLink = screen.getByRole('link', { name: /register/i });
      expect(registerLink).toBeInTheDocument();
      expect(registerLink).toHaveAttribute('href', '/register');
    });

    it('should not display user name', () => {
      render(<Navbar />);

      expect(screen.queryByText(/hello/i)).not.toBeInTheDocument();
    });

    it('should not display Logout button', () => {
      render(<Navbar />);

      expect(screen.queryByRole('button', { name: /logout/i })).not.toBeInTheDocument();
    });
  });

  describe('Logged in state', () => {
    beforeEach(() => {
      (useAuth as jest.Mock).mockReturnValue({
        user: mockUser,
        isAuthenticated: true,
        logout: mockLogout,
      });
    });

    it('should display username', () => {
      render(<Navbar />);

      expect(screen.getByText(/hello/i)).toBeInTheDocument();
      expect(screen.getByText(/testuser/i)).toBeInTheDocument();
    });

    it('should display Logout button', () => {
      render(<Navbar />);

      const logoutButton = screen.getByRole('button', { name: /logout/i });
      expect(logoutButton).toBeInTheDocument();
    });

    it('should not display Login link', () => {
      render(<Navbar />);

      expect(screen.queryByRole('link', { name: /^login$/i })).not.toBeInTheDocument();
    });

    it('should not display Register link', () => {
      render(<Navbar />);

      expect(screen.queryByRole('link', { name: /register/i })).not.toBeInTheDocument();
    });
  });

  describe('Logout functionality', () => {
    it('should call logout function when Logout button is clicked', async () => {
      const user = userEvent.setup();

      (useAuth as jest.Mock).mockReturnValue({
        user: mockUser,
        isAuthenticated: true,
        logout: mockLogout,
      });

      render(<Navbar />);

      const logoutButton = screen.getByRole('button', { name: /logout/i });
      await user.click(logoutButton);

      expect(mockLogout).toHaveBeenCalledTimes(1);
    });

    it('should redirect to home page after logout', async () => {
      const user = userEvent.setup();

      (useAuth as jest.Mock).mockReturnValue({
        user: mockUser,
        isAuthenticated: true,
        logout: mockLogout,
      });

      render(<Navbar />);

      const logoutButton = screen.getByRole('button', { name: /logout/i });
      await user.click(logoutButton);

      expect(mockPush).toHaveBeenCalledWith('/');
    });
  });

  describe('Navigation links', () => {
    it('should navigate to login page when Login link is clicked', () => {
      (useAuth as jest.Mock).mockReturnValue({
        user: null,
        isAuthenticated: false,
        logout: mockLogout,
      });

      render(<Navbar />);

      const loginLink = screen.getByRole('link', { name: /login/i });
      expect(loginLink).toHaveAttribute('href', '/login');
    });

    it('should navigate to register page when Register link is clicked', () => {
      (useAuth as jest.Mock).mockReturnValue({
        user: null,
        isAuthenticated: false,
        logout: mockLogout,
      });

      render(<Navbar />);

      const registerLink = screen.getByRole('link', { name: /register/i });
      expect(registerLink).toHaveAttribute('href', '/register');
    });
  });
});
