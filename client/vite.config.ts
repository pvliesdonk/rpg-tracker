// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { paraglideVitePlugin } from '@inlang/paraglide-js';
import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { svelteTesting } from '@testing-library/svelte/vite';
import { defineConfig } from 'vitest/config';

export default defineConfig({
	plugins: [
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},
			// A single-page app: every path the build does not know is answered
			// with this page, which starts the client-side router.
			adapter: adapter({ fallback: '200.html' })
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
			include: ['src/**/*.{ts,js,svelte}', 'tests/support/**/*.ts'],
			// Left out: Paraglide's output, type declarations, and the fixtures
			// that only a run started by wiring.test.ts executes. Vitest itself
			// leaves out the test files, the setup files and this file.
			exclude: ['src/lib/paraglide/**', '**/*.d.ts', 'tests/support/fixtures/**'],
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
