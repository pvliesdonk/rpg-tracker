// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The test support code is switched on in vite.config.ts. Each test here runs
// Vitest itself on one fixture, with the project's own test options, and
// looks at how the run ends: that shows the size check, the small-test guard
// and the warnings check are still in place after a change to the
// configuration or an upgrade of Vitest.

import { execFile } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const CLIENT = fileURLToPath(new URL('../../', import.meta.url));
const VITEST = fileURLToPath(new URL('../../node_modules/vitest/vitest.mjs', import.meta.url));
const FIXTURES = 'tests/support/fixtures';

interface Run {
	/** The exit status, or the reason there is none. */
	readonly status: number | string;
	readonly output: string;
}

/** The environment for a run: this one's, without what Vitest put in it. */
function environment(): NodeJS.ProcessEnv {
	const kept = Object.entries(process.env).filter(([name]) => !name.startsWith('VITEST'));
	return { ...Object.fromEntries(kept), NO_COLOR: '1' };
}

/** Run Vitest on one fixture, in a process of its own. */
function runFixture(name: string): Promise<Run> {
	const args = [
		VITEST,
		'run',
		`--config=${FIXTURES}/wiring.config.ts`,
		// Not the reporter Vitest picks for a terminal, CI or a coding agent.
		'--reporter=default',
		'--coverage.enabled=false',
		`${FIXTURES}/${name}.fixture.ts`
	];
	const options = { cwd: CLIENT, env: environment(), timeout: 120_000 };
	return new Promise((resolve) => {
		execFile(process.execPath, args, options, (error, stdout, stderr) => {
			const status = error === null ? 0 : (error.code ?? error.signal ?? 'unknown');
			resolve({ status, output: stdout + stderr });
		});
	});
}

describe('the test support code, in a run of Vitest', { tags: ['medium'] }, () => {
	it('passes a small test that does nothing wrong', async () => {
		const run = await runFixture('clean');

		expect(run.output).toMatch(/Tests {2}1 passed \(1\)/);
		expect(run.status).toBe(0);
	});

	it('passes a small test that is the first to turn fake timers on', async () => {
		const run = await runFixture('small-fake-timers');

		expect(run.output).toMatch(/Tests {2}1 passed \(1\)/);
		expect(run.status).toBe(0);
	});

	it('takes the small-test guard away after a test that the warnings check fails', async () => {
		const run = await runFixture('warns-then-timer');

		expect(run.output).toContain('- console.warn: the fixture warns');
		expect(run.output).toMatch(/Tests {2}1 failed \| 1 passed \(2\)/);
		expect(run.status).toBe(1);
	});

	it('takes the small-test guard away after a test whose own afterEach hook fails', async () => {
		const run = await runFixture('after-each-fails');

		expect(run.output).toContain('Error: the afterEach hook of the fixture fails');
		expect(run.output).toMatch(/Tests {2}1 failed \| 1 passed \(2\)/);
		expect(run.status).toBe(1);
	});

	it.each([
		[
			'a test without a size',
			'unsized',
			'every test must carry exactly one of the tags small, medium, large:\n' +
				'  - tests/support/fixtures/unsized.fixture.ts > has no size: no size tag'
		],
		[
			'a test with two sizes',
			'two-sizes',
			'every test must carry exactly one of the tags small, medium, large:\n' +
				'  - tests/support/fixtures/two-sizes.fixture.ts > has two sizes: several size tags (small, medium)'
		],
		[
			'a test with a tag the configuration does not define',
			'unknown-tag',
			'The tag "huge" is not defined in the configuration'
		],
		[
			'a small test that waits on a real timer',
			'small-timer',
			'SmallTestViolation: small test waited on a real timer (setTimeout); mark the test medium, or use a test double'
		],
		[
			'a small test whose code catches the error of the guard',
			'small-caught',
			"Error: the code under test caught the guard's error, but a small test waited on a real timer (setTimeout); mark the test medium, or use a test double"
		],
		[
			'a test that logs a warning',
			'warns',
			'Error: the test logged 1 warning(s) or error(s); fix the cause, or expect it with a spy:\n' +
				'  - console.warn: the fixture warns'
		],
		[
			'a test that raises a process warning without waiting for it',
			'process-warning',
			'Error: the test logged 1 warning(s) or error(s); fix the cause, or expect it with a spy:\n' +
				'  - process warning: DeprecationWarning: the fixture warns'
		]
	])('fails %s', async (_name, fixture, message) => {
		const run = await runFixture(fixture);

		expect(run.output).toContain(message);
		expect(run.status).toBe(1);
	});
});
