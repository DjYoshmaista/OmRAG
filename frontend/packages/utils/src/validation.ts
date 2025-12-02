/**
 * Validation utilities using Zod
 */

import { z } from 'zod';

/**
 * Email validation schema
 */
export const emailSchema = z.string().email('Invalid email address');

/**
 * Password validation schema
 * Requires: min 8 chars, uppercase, lowercase, number
 */
export const passwordSchema = z
  .string()
  .min(8, 'Password must be at least 8 characters')
  .regex(/[A-Z]/, 'Password must contain at least one uppercase letter')
  .regex(/[a-z]/, 'Password must contain at least one lowercase letter')
  .regex(/[0-9]/, 'Password must contain at least one number');

/**
 * Username validation schema
 * Alphanumeric, 3-20 characters
 */
export const usernameSchema = z
  .string()
  .min(3, 'Username must be at least 3 characters')
  .max(20, 'Username must be at most 20 characters')
  .regex(/^[a-zA-Z0-9_]+$/, 'Username can only contain letters, numbers, and underscores');

/**
 * URL validation schema
 */
export const urlSchema = z.string().url('Invalid URL');

/**
 * UUID validation schema
 */
export const uuidSchema = z.string().uuid('Invalid UUID');

/**
 * Port number validation schema
 */
export const portSchema = z.number().int().min(1).max(65535, 'Port must be between 1 and 65535');

/**
 * Login form validation schema
 */
export const loginFormSchema = z.object({
  username: usernameSchema,
  password: z.string().min(1, 'Password is required'),
});

/**
 * Registration form validation schema
 */
export const registerFormSchema = z
  .object({
    username: usernameSchema,
    email: emailSchema,
    password: passwordSchema,
    confirmPassword: z.string(),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: 'Passwords do not match',
    path: ['confirmPassword'],
  });

/**
 * Validate data against a Zod schema
 * Returns { success: true, data } or { success: false, errors }
 */
export function validate<T>(
  schema: z.ZodSchema<T>,
  data: unknown
): { success: true; data: T } | { success: false; errors: Record<string, string> } {
  const result = schema.safeParse(data);

  if (result.success) {
    return { success: true, data: result.data };
  }

  const errors: Record<string, string> = {};
  result.error.errors.forEach((err) => {
    const path = err.path.join('.');
    errors[path] = err.message;
  });

  return { success: false, errors };
}

/**
 * Validate a single field
 */
export function validateField<T>(
  schema: z.ZodSchema<T>,
  value: unknown
): { valid: true; value: T } | { valid: false; error: string } {
  const result = schema.safeParse(value);

  if (result.success) {
    return { valid: true, value: result.data };
  }

  return { valid: false, error: result.error.errors[0]?.message || 'Validation failed' };
}

/**
 * Check if a string is a valid email
 */
export function isEmail(value: string): boolean {
  return emailSchema.safeParse(value).success;
}

/**
 * Check if a string is a valid URL
 */
export function isUrl(value: string): boolean {
  return urlSchema.safeParse(value).success;
}

/**
 * Check if a string is a valid UUID
 */
export function isUuid(value: string): boolean {
  return uuidSchema.safeParse(value).success;
}
