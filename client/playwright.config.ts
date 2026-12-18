// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Browser tests: the built client, served by Vite's preview, in front of the
// real server, in Chromium at a phone's size. `make test-browser` runs them.

import { defineConfig, devices } from '@playwright/test';

// Not the usual 8000 and 4173, so a run never talks to a server left running there.
const API_URL = 'http://127.0.0.1:8790';
const PAGE_URL = 'http://127.0.0.1:4790';

export default defineConfig({
	testDir: './e2e',
	// The same bound as every other test, and no retry, which would hide a
	// flaky test (the writing-tests skill, Isolation).
	timeout: 300_000,
	retries: 0,
	forbidOnly: !!process.env['CI'],
	reporter: process.env['CI'] ? [['list'], ['github']] : 'list',
	use: {
		baseURL: PAGE_URL,
		// What the owner's proxy adds to every request it passes on; the server
		// trusts it from 127.0.0.1, where Vite's preview passes /api on from.
		extraHTTPHeaders: { 'Remote-User': 'browser-test' },
		trace: 'retain-on-failure'
	},
	projects: [{ name: 'phone', use: { ...devices['Pixel 7'] } }],
	webServer: [
		{
			command: 'uv run rpg-tracker --port 8790',
			cwd: '..',
			env: { RPG_TRACKER_TRUSTED_PROXIES: '127.0.0.1/32' },
			// The one path that answers without a login.
			url: `${API_URL}/api/health`,
			reuseExistingServer: false,
			timeout: 60_000
		},
		{
			command:
				'npm run build && npx --no-install vite preview --host 127.0.0.1 --port 4790 --strictPort',
			env: { API_PROXY_TARGET: API_URL },
			url: `${PAGE_URL}/`,
			reuseExistingServer: false,
			timeout: 180_000
		}
	]
});
