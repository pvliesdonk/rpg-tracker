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

aroundEach(async (runTest) => {
	let logged: string[];
	watch.start();
	try {
		await runTest();
	} finally {
		logged = watch.stop();
	}
	assertQuiet(logged);
});
