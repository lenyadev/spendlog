import { defineConfig } from 'oxlint';

export default defineConfig({
	plugins: ['typescript'],
	env: {
		browser: true,
		node: true
	},
	options: {
		typeAware: true
	},
	ignorePatterns: [
		'.svelte-kit/**',
		'build/**',
		'src/lib/components/ui/**',
		'src/lib/api/schema.d.ts'
	],
	rules: {
		'eslint/no-undef': 'off',
		'typescript/no-floating-promises': 'error',
		'typescript/await-thenable': 'error',
		'typescript/no-misused-promises': 'error',
		'typescript/require-await': 'warn',
		'typescript/no-unsafe-assignment': 'off',
		'typescript/no-unsafe-member-access': 'off',
		'typescript/no-unsafe-argument': 'off',
		'typescript/no-unsafe-call': 'off',
		'typescript/no-unsafe-return': 'off'
	}
});
