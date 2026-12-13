// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A Vitest setup file: puts the watch of `no-warnings.ts` around every test,
// and fails the test afterwards for a warning or an error it logged.
//
// It wraps the test (aroundEach), like `small-guard.setup.ts` and for the
// same reason: the console is put back also after a failing afterEach hook.

import { aroundEach } from 'vitest';
import { assertQuiet, WarningWatch } from './no-warnings.ts';

const watch = new WarningWatch();

// Kept from before any test, so that fake timers cannot replace it.
const nextTick = process.nextTick.bind(process);

aroundEach(async (runTest) => {
	watch.start();
	await runTest();
	// Node emits a warning of the process on the next tick: wait for that
	// tick, so that the warning counts for the test that raised it.
	await new Promise<void>((resolve) => {
		nextTick(resolve);
	});
	assertQuiet(watch.stop());
});
