import { defineConfig } from 'oxfmt';

export default defineConfig({
	useTabs: true,
	singleQuote: true,
	trailingComma: 'none',
	printWidth: 100,
	svelte: true,
	sortTailwindcss: {
		stylesheet: './src/app.css',
		functions: ['cn', 'clsx', 'tv']
	},
	ignorePatterns: [
		'.svelte-kit/**',
		'build/**',
		'src/lib/components/ui/**',
		'src/lib/api/schema.d.ts'
	]
});
