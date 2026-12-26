// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// CI divides the browser tests over several runners (#565). A browser or a part
// missing from its list would leave tests out, and CI would still pass.

import { readFileSync } from 'node:fs';
import { expect, test, vi } from 'vitest';

const WORKFLOW = readFileSync(new URL('../../.github/workflows/ci.yml', import.meta.url), 'utf8');

/**
 * The values one line of the browser tests' matrix lists.
 *
 * @param key - The line's name in the matrix.
 * @returns The values, in the order they are written.
 */
function listedInMatrix(key: string): string[] {
	const job = /^ {2}test-browser:\n(?:(?: {4}.*)?\n)+/m.exec(WORKFLOW)?.[0] ?? '';
	const values = new RegExp(`^ {8}${key}: \\[(.+)\\]$`, 'm').exec(job)?.[1];
	return values?.split(',').map((value) => value.trim()) ?? [];
}

test('CI runs the browser tests of every Playwright project', { tags: ['medium'] }, async () => {
	// The config makes these two for a run, a folder and an address, unless it is given them.
	vi.stubEnv('BROWSER_TEST_DATA', 'unused');
	vi.stubEnv('WEBKIT_SERVER_PATH', 'unused');
	const { default: config } = await import('../playwright.config.ts');
	vi.unstubAllEnvs();

	expect(listedInMatrix('browser')).toEqual(config.projects?.map(({ name }) => name));
});

test('CI runs every part it divides the browser tests into', { tags: ['medium'] }, () => {
	const parts = listedInMatrix('part');
	const total = /--shard=\$\{\{ matrix\.part \}\}\/(\d+)"/.exec(WORKFLOW)?.[1];

	expect(parts).toEqual(Array.from({ length: Number(total) }, (_, index) => String(index + 1)));
});
