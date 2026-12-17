// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The domain module's import rules, as eslint.config.js holds them. Each
// test lints a short source at a path under src/lib/domain/, with the
// project's own configuration, and looks at what the boundary rules report.
// A later block in a flat config replaces a rule's options for the files it
// matches, so a block added after the domain block can switch a rule off
// again for some files; these tests then fail (#74).

import { ESLint } from 'eslint';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const CLIENT = fileURLToPath(new URL('../../', import.meta.url));

// The rules the domain blocks set. Only these run: the type-aware rules need
// the file on disk, which a linted string is not.
const BOUNDARY_RULES = new Set([
	'no-restricted-imports',
	'no-restricted-syntax',
	'@typescript-eslint/triple-slash-reference'
]);

const eslint = new ESLint({
	cwd: CLIENT,
	overrideConfig: { languageOptions: { parserOptions: { projectService: false } } },
	ruleFilter: ({ ruleId }) => BOUNDARY_RULES.has(ruleId)
});

interface Report {
	readonly rule: string | null;
	readonly message: string;
}

/** What the boundary rules report for `code` saved at `file` (relative to client/). */
async function lint(file: string, code: string): Promise<Report[]> {
	const [result] = await eslint.lintText(code, { filePath: `${CLIENT}${file}` });
	return (result?.messages ?? []).map(({ ruleId, message }) => ({ rule: ruleId, message }));
}

const domainOnly: unknown = expect.stringContaining(
	'Domain code imports only other domain modules'
);

const anyText: unknown = expect.any(String);

describe('the domain import rules', { tags: ['medium'] }, () => {
	it.each([
		["a package's value", "import { mount } from 'svelte';\nexport { mount };"],
		["a package's type", "import type { Component } from 'svelte';\nexport type { Component };"],
		['a step up the tree', "export { readVersion } from '../api/client.ts';"],
		['a step up inside #lib/domain', "export { readVersion } from '#lib/domain/../api/client.ts';"],
		['the test framework, outside a test', "export { expect } from 'vitest';"]
	])('refuses an import of %s', async (_, code) => {
		expect(await lint('src/lib/domain/probe.ts', code)).toEqual([
			{ rule: 'no-restricted-imports', message: domainOnly }
		]);
	});

	it.each([
		['a dynamic import', "export const loaded = import('./purse.ts');"],
		['an import type', "export type C = import('svelte').Component;"]
	])('refuses %s', async (_, code) => {
		expect(await lint('src/lib/domain/probe.ts', code)).toEqual([
			{ rule: 'no-restricted-syntax', message: domainOnly }
		]);
	});

	it('refuses a reference to a library', async () => {
		expect(
			await lint('src/lib/domain/probe.ts', '/// <reference lib="dom" />\nexport const n = 1;')
		).toEqual([{ rule: '@typescript-eslint/triple-slash-reference', message: anyText }]);
	});

	it.each([
		['probe.svelte', '<script lang="ts">\n\tlet n = $state(0);\n</script>\n\n{n}\n'],
		['probe.svelte.ts', 'export const n = $state(0);\n'],
		['probe.svelte.js', 'export const n = $state(0);\n']
	])('refuses a Svelte file, %s', async (file, code) => {
		expect(await lint(`src/lib/domain/${file}`, code)).toEqual([
			{ rule: 'no-restricted-syntax', message: 'The domain module holds no Svelte file.' }
		]);
	});

	it.each([
		['src/lib/domain/probe.ts', "export { purseTotals } from './purse.ts';"],
		['src/lib/domain/probe.ts', "export { purseTotals } from '#lib/domain/purse.ts';"],
		['src/lib/domain/probe.test.ts', "import { expect } from 'vitest';\nexpect(1).toBe(1);"]
	])('lets %s import %s', async (file, code) => {
		expect(await lint(file, code)).toEqual([]);
	});
});
