// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import prettier from 'eslint-config-prettier';
import path from 'node:path';
import js from '@eslint/js';
import svelte from 'eslint-plugin-svelte';
import { defineConfig, includeIgnoreFile } from 'eslint/config';
import globals from 'globals';
import ts from 'typescript-eslint';

const gitignorePath = path.resolve(import.meta.dirname, '.gitignore');

// The domain module (src/lib/domain/) holds the rules of the game and must
// run anywhere TypeScript runs: in a browser, in Node, in a native shell.
const domainOnly =
	'Domain code imports only other domain modules: ./x.ts in the same directory, #lib/domain/x.ts otherwise. No Svelte, SvelteKit or other package.';

// Matches every import path that is not ./x or #lib/domain/x, and every one
// with a .. step in it.
const domainImport = /^(?!(?:\.\/|#lib\/domain\/)(?!(?:.*\/)?\.\.(?:\/|$)))/;

const fromCatalogue =
	'Text for the user must come from the message catalogue: use {m.some_message()}.';

// The attributes whose value someone reads or hears.
const readAttribute =
	'SvelteAttribute[key.name=/^(alt|title|placeholder|label|aria-(label|description|placeholder|roledescription|valuetext))$/]';

// A string with a letter in it, where an expression in the markup chooses or
// builds a text: {open ? 'Close' : 'Open'}, {name ?? 'Nobody'}, {'Total ' + n},
// {`Total ${n}`}.
const builtText =
	':matches(ConditionalExpression, LogicalExpression, BinaryExpression[operator="+"], TemplateLiteral)' +
	' > :matches(Literal[value=/\\p{L}/u], TemplateElement[value.raw=/\\p{L}/u])';

export default defineConfig(
	includeIgnoreFile(gitignorePath),
	// Generated from the server's API description (make api-client), and
	// committed, so .gitignore does not leave it out.
	{ ignores: ['src/lib/api/generated/'] },
	js.configs.recommended,
	ts.configs.strictTypeChecked,
	ts.configs.stylisticTypeChecked,
	svelte.configs.recommended,
	prettier,
	svelte.configs.prettier,
	{
		languageOptions: {
			parserOptions: { projectService: true },
			globals: { ...globals.browser, ...globals.node }
		},
		rules: {
			// typescript-eslint strongly recommend that you do not use the no-undef lint rule on TypeScript projects.
			// see: https://typescript-eslint.io/troubleshooting/faqs/eslint/#i-get-errors-from-the-no-undef-rule-about-global-variables-not-being-defined-even-though-there-are-no-typescript-errors
			'no-undef': 'off',
			// The same limits as the server (Ruff: C901, PLR0913, PLR0915). They
			// count script code only, not the blocks in a component's markup (#48).
			complexity: ['error', { max: 10 }],
			'max-params': ['error', { max: 5 }],
			'max-statements': ['error', { max: 50 }]
		}
	},
	{
		files: ['**/*.svelte', '**/*.svelte.ts', '**/*.svelte.js'],
		languageOptions: {
			parserOptions: {
				projectService: true,
				extraFileExtensions: ['.svelte'],
				parser: ts.parser
			}
		}
	},
	{
		// The client's own code reaches the server only through the generated
		// API client, in src/lib/api/client.ts. What this does not see: the
		// fetch a load function is given, called directly (#71); fetch and
		// XMLHttpRequest through globalThis, window or self, navigator.sendBeacon,
		// WebSocket, EventSource and a dynamic import() (#114).
		// It comes before the domain blocks below: for a file two blocks both
		// match, the later block's no-restricted-imports replaces the earlier
		// one's options, so the domain rule must be the later one.
		files: ['src/**/*.{ts,js,svelte}'],
		ignores: ['src/lib/api/client.ts'],
		rules: {
			'no-restricted-globals': [
				'error',
				...['fetch', 'XMLHttpRequest'].map((name) => ({
					name,
					message: 'Call the server through the generated client: #lib/api/client.ts.'
				}))
			],
			'no-restricted-imports': [
				'error',
				{
					paths: [{ name: 'openapi-fetch', message: 'Use #lib/api/client.ts.' }],
					patterns: [
						{
							group: ['**/generated/**', './generated/**'],
							message: 'Use the types that #lib/api/client.ts exports.'
						}
					]
				}
			]
		}
	},
	{
		// The boundary rule, for imports: domain code imports other domain
		// modules only. tsconfig.domain.json holds the other half: no browser
		// or Node API, checked by `make boundary-client`. Both halves are tested
		// in tests/boundary/ (#74).
		files: ['src/lib/domain/**'],
		rules: {
			'no-restricted-imports': [
				'error',
				{
					patterns: [{ regex: domainImport.source, message: domainOnly }]
				}
			],
			'no-restricted-syntax': [
				'error',
				{ selector: 'ImportExpression', message: domainOnly },
				{ selector: 'TSImportType', message: domainOnly }
			],
			// /// <reference lib="dom" /> would bring back what
			// tsconfig.domain.json leaves out.
			'@typescript-eslint/triple-slash-reference': [
				'error',
				{ lib: 'never', path: 'never', types: 'never' }
			]
		}
	},
	{
		// A domain module's tests also import the test framework.
		files: ['src/lib/domain/**/*.test.ts'],
		rules: {
			'no-restricted-imports': [
				'error',
				{
					patterns: [{ regex: `${domainImport.source}(?!vitest$)`, message: domainOnly }]
				}
			]
		}
	},
	{
		// Text in a component's markup, and in the attributes someone reads or
		// hears, must contain no letters of its own. What this does not see is
		// in issue #49: a string from <script>, an attribute that is not
		// listed, a prop of a child component.
		files: ['**/*.svelte'],
		rules: {
			'no-restricted-syntax': [
				'error',
				{
					selector: ':not(SvelteStyleElement, SvelteScriptElement) > SvelteText[value=/\\p{L}/u]',
					message: fromCatalogue
				},
				{ selector: `${readAttribute} > SvelteLiteral[value=/\\p{L}/u]`, message: fromCatalogue },
				{
					selector: `:not(SvelteAttribute) > SvelteMustacheTag ${builtText}`,
					message: fromCatalogue
				},
				{ selector: `${readAttribute} > SvelteMustacheTag ${builtText}`, message: fromCatalogue }
			]
		}
	},
	{
		// The look's separation, for markup (design page, section 11): a style
		// attribute or a style: directive would let a component set a colour
		// or a typeface the theme does not give, from a literal or from script.
		// stylelint.config.js holds the half for stylesheets, and reads a
		// <style> block only in plain CSS, so another language is refused here
		// (block-lang requires a lang option for scripts too: TypeScript, as
		// every component is written).
		files: ['src/**/*.svelte'],
		rules: {
			'svelte/no-inline-styles': 'error',
			'svelte/block-lang': ['error', { script: 'ts', style: null }]
		}
	},
	{
		// Runes ($state, $derived) need no import, so the rules above do not
		// see them: no Svelte module or component lives in the domain module.
		// Last, so that no later block's no-restricted-syntax replaces this one.
		files: ['src/lib/domain/**/*.svelte', 'src/lib/domain/**/*.svelte.{ts,js}'],
		rules: {
			'no-restricted-syntax': [
				'error',
				{ selector: 'Program', message: 'The domain module holds no Svelte file.' }
			]
		}
	}
);
