// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a test without a size.

import { expect, test } from 'vitest';

test('has no size', () => {
	expect(1 + 1).toBe(2);
});
