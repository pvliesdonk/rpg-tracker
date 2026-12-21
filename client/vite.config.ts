// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { paraglideVitePlugin } from '@inlang/paraglide-js';
import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { svelteTesting } from '@testing-library/svelte/vite';
import { functionsMixins } from 'vite-plugin-functions-mixins';
import { defineConfig } from 'vitest/config';

// The dev server and the preview pass /api on to the server, which runs as a
// process of its own (`make serve-api`), so the page finds the API beside it,
// as it does when the image serves both.
const apiProxy = { '/api': process.env['API_PROXY_TARGET'] ?? 'http://127.0.0.1:8000' };

export default defineConfig({
	server: { proxy: apiProxy },
	preview: { proxy: apiProxy },
	// Keeps the minifier from rewriting light-dark(), in which every colour of
	// the theme is written (docs/design/reference/design-systems-for-svelte.md).
	build: { cssTarget: 'esnext' },
	plugins: [
		// Turns the @function and @apply that m3-svelte's styles and the theme
		// use into plain CSS, at build time.
		functionsMixins({ deps: ['m3-svelte'] }),

		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},
			// A single-page app: every navigation to a path the build does not
			// know is answered with this page, which starts the client-side
			// router. Named index.html because FastAPI's app.frontend() takes no
			// other name; SvelteKit warns against it only when the home page is
			// prerendered, and nothing here is
			// (docs/design/reference/sveltekit-spa-served-by-python.md).
			adapter: adapter({ fallback: 'index.html' }),
			// The route is read from the address's #/... part, and the page finds
			// its own base from where it was loaded, so one build serves at the
			// root of a domain or under any path prefix (#262). It renders
			// nothing on the server and takes no page options.
			router: { type: 'hash' }
		}),

		// For component tests: resolves Svelte's browser build and clears the
		// document between tests.
		svelteTesting(),

		// Only English ships, so the locale is never read from the address or a cookie.
		paraglideVitePlugin({
			project: './project.inlang',
			outdir: './src/lib/paraglide',
			strategy: ['baseLocale'],
			emitTsDeclarations: true,
			// The same shape as `npm run generate` writes, so that lint and the
			// type check read what the tests run.
			outputStructure: 'message-modules'
		})
	],
	test: {
		include: ['src/**/*.test.ts', 'tests/**/*.test.ts'],
		environment: 'node',
		// Every test carries one size, as a tag. A tag that is not listed here
		// fails the file (strictTags); tests/support/size-runner.ts fails a test
		// with no size, or with two.
		tags: [
			{ name: 'small', description: 'One process, one thread: no sleep, subprocess, socket.' },
			{ name: 'medium', description: 'One machine: threads, subprocesses, localhost, files.' },
			{ name: 'large', description: 'A browser, or anything beyond one machine.' }
		],
		strictTags: true,
		// Vitest hands a test an empty string for a stylesheet; the theme's
		// colours are read whole, to check what ships.
		css: { include: [/src\/lib\/theme\/colours\.css/] },
		runner: './tests/support/size-runner.ts',
		// Around every test: a small test may not sleep, start a process or a
		// thread, or open a network socket; no test may log a warning or an error.
		setupFiles: ['./tests/support/small-guard.setup.ts', './tests/support/no-warnings.setup.ts'],
		// Random order of files and of tests; the seed is printed with each run.
		sequence: { shuffle: true },
		// Bounds a hang, not speed.
		testTimeout: 300_000,
		expect: { requireAssertions: true },
		coverage: {
			provider: 'v8',
			// Everything the project writes counts, also a file no test imports,
			// and also the test support code.
			include: ['src/**/*.{ts,js,svelte}', 'scripts/**/*.ts', 'tests/support/**/*.ts'],
			// Left out: generated code (Paraglide's output and the API types),
			// type declarations, and the fixtures that only a run started by
			// wiring.test.ts executes. Vitest itself leaves out the test files,
			// the setup files and this file.
			exclude: [
				'src/lib/paraglide/**',
				'src/lib/api/generated/**',
				'**/*.d.ts',
				'tests/support/fixtures/**'
			],
			// File names from the repository root (client/src/...), which is how
			// the changed-line check and SonarQube Cloud, both run at the root,
			// look them up.
			reporter: [
				'text',
				['cobertura', { projectRoot: '..' }],
				// For SonarQube Cloud, whose JavaScript analyzer reads LCOV, not
				// Cobertura (docs/design/reference/sonarqube-cloud-ci-analysis.md).
				['lcovonly', { projectRoot: '..' }]
			],
			reportsDirectory: './coverage',
			// Two floors, each on its own.
			thresholds: { statements: 90, branches: 80 }
		}
	}
});
