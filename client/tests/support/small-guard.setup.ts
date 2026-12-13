// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A Vitest setup file: puts the guard of `small-guard.ts` around every test
// tagged `small`, and fails the test afterwards for a violation that the code
// under test caught.
//
// It wraps the test (aroundEach) and does not use beforeEach and afterEach:
// Vitest skips the afterEach hooks that come after a failing one, and the
// guard would then stay in place for the tests that follow.

import { aroundEach } from 'vitest';
import { assertReported, SmallGuard } from './small-guard.ts';
import type { SmallTestViolation } from './small-guard.ts';

const guard = new SmallGuard();

aroundEach(async (runTest, { task }) => {
	let violations: SmallTestViolation[];
	if (task.tags?.includes('small')) {
		guard.install();
	}
	try {
		await runTest();
	} finally {
		violations = guard.uninstall();
	}
	assertReported(violations, task.result?.errors);
});
