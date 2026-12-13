// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a small test that is the
// first in its run to turn fake timers on, and waits on them.

import { expect, test, vi } from 'vitest';

test('waits on fake timers', { tags: ['small'] }, () => {
	const calls: string[] = [];

	vi.useFakeTimers();
	setTimeout(() => calls.push('timeout'), 1000);
	vi.advanceTimersByTime(1000);
	vi.useRealTimers();

	expect(calls).toEqual(['timeout']);
});
