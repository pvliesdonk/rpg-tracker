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
			emitTsDeclarations: true
		})
	],
	test: {
		include: ['src/**/*.test.ts'],
		environment: 'node',
		// Every test carries one size, as a tag. A tag that is not listed here
		// fails the file (strictTags).
		tags: [
			{ name: 'small', description: 'One process, one thread: no sleep, subprocess, socket.' },
			{ name: 'medium', description: 'One machine: threads, subprocesses, localhost, files.' },
			{ name: 'large', description: 'A browser, or anything beyond one machine.' }
		],
		strictTags: true,
		// Random order of files and of tests; the seed is printed with each run.
		sequence: { shuffle: true },
		// Bounds a hang, not speed.
		testTimeout: 300_000,
		expect: { requireAssertions: true }
	}
});
