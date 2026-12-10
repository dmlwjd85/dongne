import { defineConfig } from 'vitest/config';

// GitHub Pages(켜면): https://dmlwjd85.github.io/dongne/
export default defineConfig({
  base: '/dongne/',
  server: { port: 5181 },
  preview: { port: 4181 },
  test: {
    environment: 'node',
    include: ['src/**/*.test.ts'],
    testTimeout: 60000,
  },
});
