import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import RegisterForm from '@/components/auth/RegisterForm';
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

describe('RegisterForm', () => {
  const mockRegister = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
    (useAuth as jest.Mock).mockReturnValue({
      register: mockRegister,
    });
  });

  describe('Rendering', () => {
    it('should render the form', () => {
      render(<RegisterForm />);

      const form = document.querySelector('form');
      expect(form).toBeInTheDocument();
    });

    it('should have username input field', () => {
      render(<RegisterForm />);

      const usernameInput = screen.getByPlaceholderText(/username/i);
      expect(usernameInput).toBeInTheDocument();
      expect(usernameInput).toHaveAttribute('type', 'text');
      expect(usernameInput).toHaveAttribute('name', 'username');
    });

    it('should have email input field', () => {
      render(<RegisterForm />);

      const emailInput = screen.getByPlaceholderText(/email/i);
      expect(emailInput).toBeInTheDocument();
      expect(emailInput).toHaveAttribute('type', 'email');
      expect(emailInput).toHaveAttribute('name', 'email');
    });

    it('should have password input field', () => {
      render(<RegisterForm />);

      const passwordInput = screen.getByPlaceholderText(/password/i);
      expect(passwordInput).toBeInTheDocument();
      expect(passwordInput).toHaveAttribute('type', 'password');
      expect(passwordInput).toHaveAttribute('name', 'password');
    });

    it('should have Register button', () => {
      render(<RegisterForm />);

      const submitButton = screen.getByRole('button', { name: /register/i });
      expect(submitButton).toBeInTheDocument();
      expect(submitButton).toHaveAttribute('type', 'submit');
    });
  });

  describe('Form interaction', () => {
    it('should update state when username is entered', async () => {
      const user = userEvent.setup();
      render(<RegisterForm />);

      const usernameInput = screen.getByPlaceholderText(/username/i);
      await user.type(usernameInput, 'testuser');

      expect(usernameInput).toHaveValue('testuser');
    });

    it('should update state when email is entered', async () => {
      const user = userEvent.setup();
      render(<RegisterForm />);

      const emailInput = screen.getByPlaceholderText(/email/i);
      await user.type(emailInput, 'test@example.com');

      expect(emailInput).toHaveValue('test@example.com');
    });

    it('should update state when password is entered', async () => {
      const user = userEvent.setup();
      render(<RegisterForm />);

      const passwordInput = screen.getByPlaceholderText(/password/i);
      await user.type(passwordInput, 'password123');

      expect(passwordInput).toHaveValue('password123');
    });
  });

  describe('Form submission', () => {
    it('should call register function on valid form submission', async () => {
      const user = userEvent.setup();
      mockRegister.mockResolvedValueOnce(undefined);

      render(<RegisterForm />);

      await user.type(screen.getByPlaceholderText(/username/i), 'testuser');
      await user.type(screen.getByPlaceholderText(/email/i), 'test@example.com');
      await user.type(screen.getByPlaceholderText(/password/i), 'password123');

      await user.click(screen.getByRole('button', { name: /register/i }));

      await waitFor(() => {
        expect(mockRegister).toHaveBeenCalledWith({
          username: 'testuser',
          email: 'test@example.com',
          password: 'password123',
        });
      });
    });

    it('should redirect to dashboard on successful registration', async () => {
      const user = userEvent.setup();
      mockRegister.mockResolvedValueOnce(undefined);

      render(<RegisterForm />);

      await user.type(screen.getByPlaceholderText(/username/i), 'testuser');
      await user.type(screen.getByPlaceholderText(/email/i), 'test@example.com');
      await user.type(screen.getByPlaceholderText(/password/i), 'password123');

      await user.click(screen.getByRole('button', { name: /register/i }));

      await waitFor(() => {
        expect(mockPush).toHaveBeenCalledWith('/dashboard');
      });
    });
  });

  describe('Loading state', () => {
    it('should disable button while loading', async () => {
      const user = userEvent.setup();
      // Make register hang to observe loading state
      mockRegister.mockImplementation(() => new Promise(() => {}));

      render(<RegisterForm />);

      await user.type(screen.getByPlaceholderText(/username/i), 'testuser');
      await user.type(screen.getByPlaceholderText(/email/i), 'test@example.com');
      await user.type(screen.getByPlaceholderText(/password/i), 'password123');

      await user.click(screen.getByRole('button', { name: /register/i }));

      await waitFor(() => {
        const button = screen.getByRole('button');
        expect(button).toBeDisabled();
        expect(button).toHaveTextContent(/creating account/i);
      });
    });
  });

  describe('Error handling', () => {
    it('should display error message on registration failure', async () => {
      const user = userEvent.setup();
      mockRegister.mockRejectedValueOnce(new Error('Email already registered'));

      render(<RegisterForm />);

      await user.type(screen.getByPlaceholderText(/username/i), 'testuser');
      await user.type(screen.getByPlaceholderText(/email/i), 'existing@example.com');
      await user.type(screen.getByPlaceholderText(/password/i), 'password123');

      await user.click(screen.getByRole('button', { name: /register/i }));

      await waitFor(() => {
        expect(screen.getByText(/email already registered/i)).toBeInTheDocument();
      });
    });

    it('should display validation error for short username', async () => {
      const user = userEvent.setup();
      render(<RegisterForm />);

      await user.type(screen.getByPlaceholderText(/username/i), 'ab');
      await user.type(screen.getByPlaceholderText(/email/i), 'test@example.com');
      await user.type(screen.getByPlaceholderText(/password/i), 'password123');

      await user.click(screen.getByRole('button', { name: /register/i }));

      await waitFor(() => {
        expect(screen.getByText(/username must be at least 3 characters/i)).toBeInTheDocument();
      });

      // Register should not be called
      expect(mockRegister).not.toHaveBeenCalled();
    });

    it('should have HTML5 email validation enabled', () => {
      render(<RegisterForm />);

      const emailInput = screen.getByPlaceholderText(/email/i);
      // type="email" enables browser validation for email format
      expect(emailInput).toHaveAttribute('type', 'email');
      expect(emailInput).toHaveAttribute('required');
    });

    it('should not call register when form has validation errors', async () => {
      const user = userEvent.setup();
      render(<RegisterForm />);

      // Submit empty form - HTML5 validation should prevent submission
      const submitButton = screen.getByRole('button', { name: /register/i });
      await user.click(submitButton);

      // register should not be called due to validation
      expect(mockRegister).not.toHaveBeenCalled();
    });

    it('should display validation error for short password', async () => {
      const user = userEvent.setup();
      render(<RegisterForm />);

      await user.type(screen.getByPlaceholderText(/username/i), 'testuser');
      await user.type(screen.getByPlaceholderText(/email/i), 'test@example.com');
      await user.type(screen.getByPlaceholderText(/password/i), '12345');

      await user.click(screen.getByRole('button', { name: /register/i }));

      await waitFor(() => {
        expect(screen.getByText(/password must be at least 6 characters/i)).toBeInTheDocument();
      });

      expect(mockRegister).not.toHaveBeenCalled();
    });

    it('should handle generic error', async () => {
      const user = userEvent.setup();
      mockRegister.mockRejectedValueOnce('Something went wrong');

      render(<RegisterForm />);

      await user.type(screen.getByPlaceholderText(/username/i), 'testuser');
      await user.type(screen.getByPlaceholderText(/email/i), 'test@example.com');
      await user.type(screen.getByPlaceholderText(/password/i), 'password123');

      await user.click(screen.getByRole('button', { name: /register/i }));

      await waitFor(() => {
        expect(screen.getByText(/unexpected error/i)).toBeInTheDocument();
      });
    });
  });
});
