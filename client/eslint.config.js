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

const fromCatalogue =
	'Text for the user must come from the message catalogue: use {m.some_message()}.';

export default defineConfig(
	includeIgnoreFile(gitignorePath),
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
			// The same limits as the server (Ruff: C901, PLR0913, PLR0915).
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
		// Text in a component's markup, and in the attributes a person reads or
		// hears, must contain no letters of its own. It does not see a string
		// that is built in <script>, or an attribute that is not listed.
		files: ['**/*.svelte'],
		rules: {
			'no-restricted-syntax': [
				'error',
				{
					selector: ':not(SvelteStyleElement, SvelteScriptElement) > SvelteText[value=/\\p{L}/u]',
					message: fromCatalogue
				},
				{
					selector:
						'SvelteAttribute[key.name=/^(alt|title|placeholder|label|aria-(label|description|placeholder|roledescription|valuetext))$/] > SvelteLiteral[value=/\\p{L}/u]',
					message: fromCatalogue
				}
			]
		}
	}
);
