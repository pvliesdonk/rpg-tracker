// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { afterEach, describe, expect, it, vi } from 'vitest';
import { apiBaseUrl } from './config.ts';

describe('apiBaseUrl', { tags: ['small'] }, () => {
	afterEach(() => {
		vi.unstubAllEnvs();
	});

	it('is the page’s own origin when no address is set', () => {
		vi.stubEnv('VITE_API_BASE_URL', undefined);

		expect(apiBaseUrl()).toBe('');
	});

	it('is the address set at build time', () => {
		vi.stubEnv('VITE_API_BASE_URL', 'https://notebook.example');

		expect(apiBaseUrl()).toBe('https://notebook.example');
	});
});
