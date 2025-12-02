import { defineConfig } from 'vitest/config';
import path from 'path';

export default defineConfig({
  test: {
    globals: true,
    environment: 'happy-dom',
    setupFiles: [path.resolve(__dirname, './vitest.setup.ts')],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html', 'lcov'],
      exclude: [
        'node_modules/',
        'dist/',
        '**/*.config.ts',
        '**/*.d.ts',
        '**/index.ts',
        '**/__tests__/**',
        '**/*.test.ts',
        '**/*.test.tsx',
      ],
      thresholds: {
        lines: 85,
        functions: 85,
        branches: 85,
        statements: 85,
      },
    },
  },
  resolve: {
    alias: {
      '@omrag/types': path.resolve(__dirname, './packages/types/src'),
      '@omrag/api-client': path.resolve(__dirname, './packages/api-client/src'),
      '@omrag/ui': path.resolve(__dirname, './packages/ui/src'),
      '@omrag/utils': path.resolve(__dirname, './packages/utils/src'),
    },
  },
});
