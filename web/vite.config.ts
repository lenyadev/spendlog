import tailwindcss from '@tailwindcss/vite';
import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

const proxy = {
	'/api': {
		target: 'http://localhost:8000',
		changeOrigin: true,
		rewrite: (path: string) => path.replace(/^\/api/, ''),
		cookiePathRewrite: { '/auth': '/api/auth' }
	}
};
export default defineConfig({
	plugins: [tailwindcss(), sveltekit({ adapter: adapter({ fallback: 'index.html' }) })],
	build: {
		cssMinify: false
	},
	server: { proxy }
});
