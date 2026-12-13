// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a small test whose own
// afterEach hook fails, and after it a medium test that waits on a real
// timer. Vitest skips the hooks that come after a failing afterEach hook; the
// medium test shows that the small-test guard was taken away all the same.

import { afterEach, describe, expect, test } from 'vitest';

describe('in this order', { shuffle: false }, () => {
	describe('a small test', () => {
		afterEach(() => {
			throw new Error('the afterEach hook of the fixture fails');
		});

		test('fails in its afterEach hook', { tags: ['small'] }, () => {
			expect(1 + 1).toBe(2);
		});
	});

	test('waits on a real timer', { tags: ['medium'] }, async () => {
		await new Promise((resolve) => setTimeout(resolve, 1));
		expect(1 + 1).toBe(2);
	});
});
