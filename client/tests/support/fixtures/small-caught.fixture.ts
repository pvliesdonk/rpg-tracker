// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a small test whose code
// catches the error of the small-test guard, so the test body passes.

import { expect, test } from 'vitest';

test('catches the error of the guard', { tags: ['small'] }, () => {
	let caught: unknown;
	try {
		setTimeout(() => undefined, 1);
	} catch (error) {
		caught = error;
	}
	expect(caught).toBeInstanceOf(Error);
});
