import { defineConfig } from 'vite'; import { fileURLToPath } from 'node:url';
export default defineConfig({ base: './', resolve: { alias: { postprocessing: fileURLToPath(new URL('./src/nopost.js', import.meta.url)) } }, optimizeDeps: { exclude: ['n8ao'] }, build: { target: 'es2022', chunkSizeWarningLimit: 2000 }, server: { hmr: false } });
