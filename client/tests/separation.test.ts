// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The look's separation (design page, section 11): a component takes its
// colours and its typeface from the theme. Each test lints a short component
// with the project's own configuration, stylelint.config.js for its styles and
// eslint.config.js for its markup, and looks at what they report.

import { ESLint } from 'eslint';
import { fileURLToPath } from 'node:url';
import stylelint from 'stylelint';
import { describe, expect, it } from 'vitest';
import config from '../stylelint.config.js';

const CLIENT = fileURLToPath(new URL('../', import.meta.url));

/** The rules stylelint reports for a component whose <style> block holds `css`. */
async function styleRules(css: string): Promise<string[]> {
	const { results } = await stylelint.lint({
		code: `<p class="a">x</p>\n<style>\n\t.a { ${css} }\n</style>\n`,
		codeFilename: `${CLIENT}src/lib/view/Probe.svelte`,
		config
	});
	return (results[0]?.warnings ?? []).map(({ rule }) => rule);
}

describe("a component's styles", { tags: ['medium'] }, () => {
	it.each([
		['a hex colour', 'color: #a0522d;', 'color-no-hex'],
		['a named colour', 'color: red;', 'color-named'],
		['a named colour given to a theme property', '--m3c-primary: blue;', 'color-named'],
		['a colour function', 'background: rgb(1 2 3);', 'function-disallowed-list'],
		[
			'a colour mixed from the theme',
			'color: color-mix(in srgb, var(--m3c-primary), var(--m3c-surface));',
			'function-disallowed-list'
		],
		['a typeface', 'font-family: serif;', 'property-disallowed-list'],
		["m3-svelte's typeface property", '--m3-font: serif;', 'property-disallowed-list'],
		[
			"another of m3-svelte's typeface properties",
			'--m3-font-mono: monospace;',
			'property-disallowed-list'
		],
		[
			'a colour chosen for contrast',
			'color: contrast-color(var(--m3c-surface));',
			'function-disallowed-list'
		],
		['a colour from CSS Color HDR', 'color: jzczhz(0.5 0.1 30);', 'function-disallowed-list'],
		[
			'a theme colour made translucent',
			'color: alpha(from var(--m3c-primary) / 50%);',
			'function-disallowed-list'
		],
		[
			'a typeface in the font shorthand',
			'font: 12px serif;',
			'declaration-property-value-disallowed-list'
		]
	])('refuses %s', async (_, css, rule) => {
		expect(await styleRules(css)).toEqual([rule]);
	});

	it.each([
		["the theme's colours", 'color: var(--m3c-on-surface); background: var(--m3c-surface);'],
		[
			'a keyword that names no colour',
			'background: transparent; border-color: currentColor; color: inherit;'
		],
		[
			"one of the theme's colours given to another of its properties",
			'--m3c-primary: var(--m3c-tertiary);'
		],
		["the font shorthand's keywords", 'font: inherit;'],
		['a font taken whole from the theme', 'font: var(--m3-font-body-large);']
	])('allows %s', async (_, css) => {
		expect(await styleRules(css)).toEqual([]);
	});

	it('refuses a colour in a style attribute', async () => {
		const { results } = await stylelint.lint({
			code: '<p style="color: #a0522d">x</p>\n',
			codeFilename: `${CLIENT}src/lib/view/Probe.svelte`,
			config
		});

		expect((results[0]?.warnings ?? []).map(({ rule }) => rule)).toEqual(['color-no-hex']);
	});
});

// Only the rules under test run: the type-aware rules need the file on disk,
// which a linted string is not.
const MARKUP_RULES = new Set(['svelte/no-inline-styles', 'svelte/block-lang']);
const eslint = new ESLint({
	cwd: CLIENT,
	overrideConfig: { languageOptions: { parserOptions: { projectService: false } } },
	ruleFilter: ({ ruleId }) => MARKUP_RULES.has(ruleId)
});

/** The rules ESLint reports for `code` saved as a component. */
async function markupRules(code: string): Promise<(string | null)[]> {
	const [result] = await eslint.lintText(code, { filePath: `${CLIENT}src/lib/view/Probe.svelte` });
	return (result?.messages ?? []).map(({ ruleId }) => ruleId);
}

describe("a component's markup", { tags: ['medium'] }, () => {
	it.each([
		['a style attribute', '<p style="margin: 0">x</p>\n'],
		[
			'a style: directive',
			'<script lang="ts">\n\tlet c = $state("");\n</script>\n\n<p style:color={c}>x</p>\n'
		]
	])('refuses %s', async (_, code) => {
		expect(await markupRules(code)).toEqual(['svelte/no-inline-styles']);
	});

	it('refuses a <style> block in a language stylelint may not read', async () => {
		expect(
			await markupRules('<p>x</p>\n\n<style lang="scss">\n\tp { margin: 0; }\n</style>\n')
		).toEqual(['svelte/block-lang']);
	});

	it('allows a <style> block in CSS beside a script in TypeScript', async () => {
		expect(
			await markupRules(
				'<script lang="ts">\n\tlet n = $state(0);\n</script>\n\n<p>{n}</p>\n\n<style>\n\tp { margin: 0; }\n</style>\n'
			)
		).toEqual([]);
	});
});
