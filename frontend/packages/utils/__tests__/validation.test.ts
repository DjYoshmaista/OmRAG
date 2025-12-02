import { describe, it, expect } from 'vitest';
import {
  emailSchema,
  passwordSchema,
  usernameSchema,
  urlSchema,
  uuidSchema,
  portSchema,
  loginFormSchema,
  registerFormSchema,
  validate,
  validateField,
  isEmail,
  isUrl,
  isUuid,
} from '../src/validation';

describe('@omrag/utils - Validation Schemas', () => {
  describe('emailSchema', () => {
    it('should validate correct email addresses', () => {
      const validEmails = [
        'test@example.com',
        'user.name@example.co.uk',
        'user+tag@example.com',
        'user_name@example.com',
      ];

      validEmails.forEach((email) => {
        const result = emailSchema.safeParse(email);
        expect(result.success).toBe(true);
      });
    });

    it('should reject invalid email addresses', () => {
      const invalidEmails = [
        'notanemail',
        '@example.com',
        'user@',
        'user @example.com',
        'user@example',
      ];

      invalidEmails.forEach((email) => {
        const result = emailSchema.safeParse(email);
        expect(result.success).toBe(false);
      });
    });
  });

  describe('passwordSchema', () => {
    it('should validate strong passwords', () => {
      const validPasswords = [
        'SecurePass123!',
        'MyP@ssw0rd',
        'C0mpl3x!ty',
        'Str0ng#Pass',
        'ValidPass1', // Has uppercase, lowercase, number - special char not required
      ];

      validPasswords.forEach((password) => {
        const result = passwordSchema.safeParse(password);
        expect(result.success).toBe(true);
      });
    });

    it('should reject weak passwords', () => {
      const invalidPasswords = [
        'short',           // Too short (< 8 chars)
        'nouppercaseorno123', // No uppercase
        'NOLOWERCASE123',  // No lowercase
        'NoNumbers',       // No number (only 8 chars, needs to be longer to fail)
        'alllowercase1',   // No uppercase (8 chars, lowercase + number but no uppercase)
      ];

      invalidPasswords.forEach((password) => {
        const result = passwordSchema.safeParse(password);
        expect(result.success).toBe(false);
      });
    });
  });

  describe('usernameSchema', () => {
    it('should validate correct usernames', () => {
      const validUsernames = ['user123', 'john_doe', 'test_user_1', 'Alice_Bob_123'];

      validUsernames.forEach((username) => {
        const result = usernameSchema.safeParse(username);
        expect(result.success).toBe(true);
      });
    });

    it('should reject invalid usernames', () => {
      const invalidUsernames = [
        'ab',                // Too short (min 3)
        'a'.repeat(21),      // Too long (max 20)
        'user@name',         // Invalid character (@)
        'user name',         // Invalid character (space)
        'user-name',         // Invalid character (hyphen)
      ];

      invalidUsernames.forEach((username) => {
        const result = usernameSchema.safeParse(username);
        expect(result.success).toBe(false);
      });
    });
  });

  describe('urlSchema', () => {
    it('should validate correct URLs', () => {
      const validURLs = [
        'https://example.com',
        'http://localhost:3000',
        'https://api.example.com/v1/endpoint',
        'http://192.168.1.1:8080',
      ];

      validURLs.forEach((url) => {
        const result = urlSchema.safeParse(url);
        expect(result.success).toBe(true);
      });
    });

    it('should reject invalid URLs', () => {
      const invalidURLs = [
        'not-a-url',
        'example.com',  // Missing protocol
        '//example.com',
      ];

      invalidURLs.forEach((url) => {
        const result = urlSchema.safeParse(url);
        expect(result.success).toBe(false);
      });
    });
  });

  describe('uuidSchema', () => {
    it('should validate correct UUIDs', () => {
      const validUUIDs = [
        '550e8400-e29b-41d4-a716-446655440000',
        'c73bcdcc-2669-4bf6-81d3-e4ae73fb11fd',
        '123e4567-e89b-12d3-a456-426614174000',
      ];

      validUUIDs.forEach((uuid) => {
        const result = uuidSchema.safeParse(uuid);
        expect(result.success).toBe(true);
      });
    });

    it('should reject invalid UUIDs', () => {
      const invalidUUIDs = [
        'not-a-uuid',
        '550e8400-e29b-41d4-a716',
        '550e8400-e29b-41d4-a716-44665544000g',
      ];

      invalidUUIDs.forEach((uuid) => {
        const result = uuidSchema.safeParse(uuid);
        expect(result.success).toBe(false);
      });
    });
  });

  describe('portSchema', () => {
    it('should validate correct port numbers', () => {
      const validPorts = [80, 443, 3000, 8080, 65535];

      validPorts.forEach((port) => {
        const result = portSchema.safeParse(port);
        expect(result.success).toBe(true);
      });
    });

    it('should reject invalid port numbers', () => {
      const invalidPorts = [0, -1, 65536, 100000];

      invalidPorts.forEach((port) => {
        const result = portSchema.safeParse(port);
        expect(result.success).toBe(false);
      });
    });
  });

  describe('loginFormSchema', () => {
    it('should validate correct login form data', () => {
      const validData = {
        username: 'testuser',
        password: 'anypassword',
      };

      const result = loginFormSchema.safeParse(validData);
      expect(result.success).toBe(true);
    });

    it('should reject invalid login form data', () => {
      const invalidDataSets = [
        { username: '', password: 'password' },
        { username: 'testuser', password: '' },
        { username: 'ab', password: 'password' },  // Username too short
      ];

      invalidDataSets.forEach((data) => {
        const result = loginFormSchema.safeParse(data);
        expect(result.success).toBe(false);
      });
    });
  });

  describe('registerFormSchema', () => {
    it('should validate correct registration form data', () => {
      const validData = {
        username: 'testuser',
        email: 'test@example.com',
        password: 'SecurePass123!',
        confirmPassword: 'SecurePass123!',
      };

      const result = registerFormSchema.safeParse(validData);
      expect(result.success).toBe(true);
    });

    it('should reject mismatched passwords', () => {
      const invalidData = {
        username: 'testuser',
        email: 'test@example.com',
        password: 'SecurePass123!',
        confirmPassword: 'DifferentPass123!',
      };

      const result = registerFormSchema.safeParse(invalidData);
      expect(result.success).toBe(false);
    });

    it('should reject weak passwords', () => {
      const invalidData = {
        username: 'testuser',
        email: 'test@example.com',
        password: 'weak',
        confirmPassword: 'weak',
      };

      const result = registerFormSchema.safeParse(invalidData);
      expect(result.success).toBe(false);
    });
  });
});

describe('@omrag/utils - Validation Utilities', () => {
  describe('validate function', () => {
    it('should return success for valid data', () => {
      const result = validate(emailSchema, 'test@example.com');
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data).toBe('test@example.com');
      }
    });

    it('should return errors for invalid data', () => {
      const result = validate(emailSchema, 'invalid-email');
      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.errors).toBeDefined();
        expect(Object.keys(result.errors).length).toBeGreaterThan(0);
      }
    });

    it('should format errors with proper paths', () => {
      const result = validate(registerFormSchema, {
        username: 'ab',
        email: 'invalid',
        password: 'weak',
        confirmPassword: 'different',
      });

      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.errors).toHaveProperty('username');
        expect(result.errors).toHaveProperty('email');
        expect(result.errors).toHaveProperty('password');
      }
    });
  });

  describe('validateField function', () => {
    it('should return valid for correct data', () => {
      const result = validateField(emailSchema, 'test@example.com');
      expect(result.valid).toBe(true);
      if (result.valid) {
        expect(result.value).toBe('test@example.com');
      }
    });

    it('should return error for invalid data', () => {
      const result = validateField(emailSchema, 'invalid-email');
      expect(result.valid).toBe(false);
      if (!result.valid) {
        expect(result.error).toBeDefined();
        expect(typeof result.error).toBe('string');
      }
    });
  });

  describe('isEmail function', () => {
    it('should return true for valid emails', () => {
      expect(isEmail('test@example.com')).toBe(true);
      expect(isEmail('user.name@example.co.uk')).toBe(true);
    });

    it('should return false for invalid emails', () => {
      expect(isEmail('not-an-email')).toBe(false);
      expect(isEmail('user@')).toBe(false);
    });
  });

  describe('isUrl function', () => {
    it('should return true for valid URLs', () => {
      expect(isUrl('https://example.com')).toBe(true);
      expect(isUrl('http://localhost:3000')).toBe(true);
    });

    it('should return false for invalid URLs', () => {
      expect(isUrl('not-a-url')).toBe(false);
      expect(isUrl('example.com')).toBe(false);
    });
  });

  describe('isUuid function', () => {
    it('should return true for valid UUIDs', () => {
      expect(isUuid('550e8400-e29b-41d4-a716-446655440000')).toBe(true);
      expect(isUuid('c73bcdcc-2669-4bf6-81d3-e4ae73fb11fd')).toBe(true);
    });

    it('should return false for invalid UUIDs', () => {
      expect(isUuid('not-a-uuid')).toBe(false);
      expect(isUuid('550e8400-e29b-41d4-a716')).toBe(false);
    });
  });
});
