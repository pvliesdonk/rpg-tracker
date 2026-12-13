// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a small test that does
// nothing wrong. It shows that the other fixtures fail for what they do.

import { expect, test } from 'vitest';

test('is a clean small test', { tags: ['small'] }, () => {
	expect(1 + 1).toBe(2);
});
