// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { purseTotals } from './purse.ts';

describe('purseTotals', { tags: ['small'] }, () => {
	it('gives no totals for no changes', () => {
		expect(purseTotals([])).toEqual({});
	});

	it('adds the amounts of one denomination over all changes', () => {
		expect(purseTotals([{ gp: 12 }, { gp: 30 }])).toEqual({ gp: 42 });
	});

	it('keeps each denomination apart', () => {
		expect(purseTotals([{ gp: 12, sp: 5 }, { cp: 40 }])).toEqual({ gp: 12, sp: 5, cp: 40 });
	});

	it('takes a negative amount off the total', () => {
		expect(purseTotals([{ gp: 12 }, { gp: -5 }])).toEqual({ gp: 7 });
	});

	it('keeps a denomination whose total is zero', () => {
		expect(purseTotals([{ gp: 5 }, { gp: -5 }])).toEqual({ gp: 0 });
	});

	it.each([1.5, Number.NaN, Number.POSITIVE_INFINITY, 2 ** 53])(
		'refuses the amount %s, naming the denomination',
		(amount) => {
			expect(() => purseTotals([{ gp: 1 }, { gp: amount }])).toThrow(
				new RangeError(`the amount of gp must be a whole number, not ${String(amount)}`)
			);
		}
	);

	it.each([
		['above', Number.MAX_SAFE_INTEGER, 1],
		['below', Number.MIN_SAFE_INTEGER, -1]
	])('refuses a total %s the range of exact whole numbers', (_side, first, second) => {
		expect(() => purseTotals([{ gp: first }, { gp: second }])).toThrow(
			new RangeError('the total of gp is outside the range of exact whole numbers')
		);
	});

	it('treats a denomination named like a prototype member as any other', () => {
		const change = JSON.parse('{"__proto__": 1, "constructor": 2}') as Record<string, number>;

		const totals = purseTotals([change]);

		expect(Object.entries(totals)).toEqual([
			['__proto__', 1],
			['constructor', 2]
		]);
		expect(Object.getPrototypeOf(totals)).toBe(Object.prototype);
	});
});
