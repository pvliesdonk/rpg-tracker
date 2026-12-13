// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a test with a tag the
// configuration does not define.

import { expect, test } from 'vitest';

test('has an unknown tag', { tags: ['huge'] }, () => {
	expect(1 + 1).toBe(2);
});
