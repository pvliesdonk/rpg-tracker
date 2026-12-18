// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Browser tests in Chromium at a phone's size: the built client served by
// Vite's preview in front of the real server, and the build served by the
// server itself under a path prefix. `make test-browser` runs them.

import { defineConfig, devices } from '@playwright/test';

// Not the usual 8000 and 4173, so a run never talks to a server left running there.
const API_URL = 'http://127.0.0.1:8790';
const PAGE_URL = 'http://127.0.0.1:4790';
// The build served by the server, as in the image, and mounted under /tracker
// by e2e/prefix-proxy.ts (#262).
const IMAGE_LIKE_URL = 'http://127.0.0.1:8791';
const PREFIX_PROXY_URL = 'http://127.0.0.1:4791';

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
		},
		{
			// The server serving the build itself, as the image does: Vite's
			// preview serves SvelteKit's own output, not the adapter's build/,
			// so it would not show the files the image ships (#262).
			command: 'uv run rpg-tracker --port 8791',
			cwd: '..',
			env: { RPG_TRACKER_TRUSTED_PROXIES: '127.0.0.1/32', RPG_TRACKER_CLIENT_DIR: 'client/build' },
			url: `${IMAGE_LIKE_URL}/api/health`,
			reuseExistingServer: false,
			timeout: 60_000
		},
		{
			command: 'node e2e/prefix-proxy.ts 4791 8791',
			url: `${PREFIX_PROXY_URL}/tracker/`,
			reuseExistingServer: false,
			timeout: 180_000
		}
	]
});
