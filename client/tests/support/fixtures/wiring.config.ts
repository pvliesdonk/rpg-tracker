// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The Vitest configuration that wiring.test.ts runs the fixtures with: the
// test options of the project (tags, runner, setup files), and only the
// fixtures as test files.
//
// The options are spread, not merged: mergeConfig() would add the fixtures to
// the project's own test files instead of replacing them. The Vite plugins
// are left out: no fixture needs them, and SvelteKit's would rewrite
// generated files while the suite that started this run still reads them.

import { defineConfig } from 'vitest/config';
import base from '../../../vite.config.ts';

export default defineConfig({
	test: { ...base.test, include: ['tests/support/fixtures/*.fixture.ts'] }
});
