// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { expect, test } from 'vitest';
import { ssr } from './+layout.ts';

// The design builds the client as a single-page app, which is also what lets
// a native shell wrap the same build later. Nothing else fails when this
// option flips: the build writes the fallback page either way.
test('nothing is rendered on a server', { tags: ['small'] }, () => {
	expect(ssr).toBe(false);
});
