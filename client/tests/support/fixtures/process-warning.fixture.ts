// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Fixture for wiring.test.ts, not part of the suite: a test that raises a
// warning of the Node process and does not wait for it. Node emits such a
// warning on the next tick.

import { expect, test } from 'vitest';

test('raises a process warning', { tags: ['small'] }, () => {
	process.emitWarning('the fixture warns', 'DeprecationWarning');
	expect(1 + 1).toBe(2);
});
