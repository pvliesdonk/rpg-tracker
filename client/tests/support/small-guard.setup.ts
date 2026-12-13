// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A Vitest setup file: puts the guard of `small-guard.ts` around every test
// tagged `small`, and fails the test afterwards for a violation that the code
// under test caught.

import { afterEach, beforeEach } from 'vitest';
import { assertReported, SmallGuard } from './small-guard.ts';

const guard = new SmallGuard();

beforeEach(({ task }) => {
	if (task.tags?.includes('small')) {
		guard.install();
	}
});

afterEach(({ task }) => {
	assertReported(guard.uninstall(), task.result?.errors);
});
