// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a test that logs a
// warning.

import { expect, test } from 'vitest';

test('logs a warning', { tags: ['small'] }, () => {
	console.warn('the fixture warns');
	expect(1 + 1).toBe(2);
});
