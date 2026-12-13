// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a small test that waits
// on a real timer.

import { expect, test } from 'vitest';

test('waits on a real timer', { tags: ['small'] }, async () => {
	await new Promise((resolve) => setTimeout(resolve, 1));
	expect(1 + 1).toBe(2);
});
