// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a small test that logs a
// warning, and after it a medium test that waits on a real timer. The
// warnings check fails the first test inside the small-test guard's wrapper;
// the medium test shows that the guard was taken away all the same.

import { describe, expect, test } from 'vitest';

describe('in this order', { shuffle: false }, () => {
	test('logs a warning', { tags: ['small'] }, () => {
		console.warn('the fixture warns');
		expect(1 + 1).toBe(2);
	});

	test('waits on a real timer', { tags: ['medium'] }, async () => {
		await new Promise((resolve) => setTimeout(resolve, 1));
		expect(1 + 1).toBe(2);
	});
});
