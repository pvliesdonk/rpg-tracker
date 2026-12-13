// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a test with two sizes.

import { expect, test } from 'vitest';

test('has two sizes', { tags: ['small', 'medium'] }, () => {
	expect(1 + 1).toBe(2);
});
