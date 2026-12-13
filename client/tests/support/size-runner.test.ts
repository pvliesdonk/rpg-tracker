// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { checkSizes, unsized } from './size-runner.ts';

describe('unsized', { tags: ['small'] }, () => {
	it.each([['small'], ['medium'], ['large']])('accepts a test tagged %s', (size) => {
		const file = { name: 'a.test.ts', tasks: [{ name: 'adds', tags: [size] }] };

		expect(unsized(file)).toEqual([]);
	});

	it('accepts another tag beside the size', () => {
		const file = { name: 'a.test.ts', tasks: [{ name: 'adds', tags: ['slow', 'small'] }] };

		expect(unsized(file)).toEqual([]);
	});

	it.each([
		['no tags at all', {}],
		['no tags', { tags: [] }],
		['only another tag', { tags: ['slow'] }]
	])('names a test with %s', (_name, tags) => {
		const file = { name: 'a.test.ts', tasks: [{ name: 'adds', ...tags }] };

		expect(unsized(file)).toEqual(['a.test.ts > adds: no size tag']);
	});

	it('names a test with two sizes, and the sizes', () => {
		const file = { name: 'a.test.ts', tasks: [{ name: 'adds', tags: ['small', 'medium'] }] };

		expect(unsized(file)).toEqual(['a.test.ts > adds: several size tags (small, medium)']);
	});

	it('finds a test inside nested suites, and names it in full', () => {
		const test = { name: 'adds', fullTestName: 'purse > totals > adds' };
		const sized = { name: 'subtracts', fullTestName: 'purse > subtracts', tags: ['small'] };
		const inner = { name: 'totals', tasks: [test] };
		const file = { name: 'a.test.ts', tasks: [{ name: 'purse', tasks: [inner, sized] }] };

		expect(unsized(file)).toEqual(['a.test.ts > purse > totals > adds: no size tag']);
	});
});

describe('checkSizes', { tags: ['small'] }, () => {
	it('accepts files in which every test has one size', () => {
		const files = [
			{ name: 'a.test.ts', tasks: [{ name: 'adds', tags: ['small'] }] },
			{ name: 'b.test.ts', tasks: [] }
		];

		expect(() => {
			checkSizes(files);
		}).not.toThrow();
	});

	it('fails with every unsized test of every file', () => {
		const files = [
			{ name: 'a.test.ts', tasks: [{ name: 'adds' }] },
			{ name: 'b.test.ts', tasks: [{ name: 'subtracts', tags: ['small', 'large'] }] }
		];

		expect(() => {
			checkSizes(files);
		}).toThrow(
			'every test must carry exactly one of the tags small, medium, large:\n' +
				'  - a.test.ts > adds: no size tag\n' +
				'  - b.test.ts > subtracts: several size tags (small, large)'
		);
	});
});
