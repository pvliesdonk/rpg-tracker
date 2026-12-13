// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The watch's own logic, on a console and a warning source made here: nothing
// these tests log reaches the real console, or the watch that the setup file
// puts around every test.

import { EventEmitter } from 'node:events';
import { describe, expect, it, vi } from 'vitest';
import { assertQuiet, WarningWatch } from './no-warnings.ts';
import type { WatchedConsole } from './no-warnings.ts';

/** A console that remembers what reached it. Plain functions, not mocks. */
function madeConsole(): { target: WatchedConsole; original: WatchedConsole; reached: unknown[][] } {
	const reached: unknown[][] = [];
	const original: WatchedConsole = {
		warn: (...args) => {
			reached.push(['warn', ...args]);
		},
		error: (...args) => {
			reached.push(['error', ...args]);
		}
	};
	return { target: { ...original }, original, reached };
}

function deprecation(message: string): Error {
	return Object.assign(new Error(message), { name: 'DeprecationWarning' });
}

describe('WarningWatch', { tags: ['small'] }, () => {
	it('gives nothing for a quiet test', () => {
		const watch = new WarningWatch(madeConsole().target, new EventEmitter());

		watch.start();

		expect(watch.stop()).toEqual([]);
	});

	it('gives a warning as one formatted line, and still prints it', () => {
		const { target, reached } = madeConsole();
		const watch = new WarningWatch(target, new EventEmitter());

		watch.start();
		target.warn('low on %s', 'coins');

		expect(watch.stop()).toEqual(['console.warn: low on coins']);
		expect(reached).toEqual([['warn', 'low on %s', 'coins']]);
	});

	it('gives an error with its name and message', () => {
		const { target } = madeConsole();
		const watch = new WarningWatch(target, new EventEmitter());

		watch.start();
		target.error(new Error('boom'));
		const logged = watch.stop();

		expect(logged).toHaveLength(1);
		expect(logged[0]).toMatch(/^console\.error: Error: boom/);
	});

	it('gives a warning of the process', () => {
		const source = new EventEmitter();
		const watch = new WarningWatch(madeConsole().target, source);

		watch.start();
		source.emit('warning', deprecation('old call'));

		expect(watch.stop()).toEqual(['process warning: DeprecationWarning: old call']);
	});

	it('gives the lines in the order they were logged', () => {
		const { target } = madeConsole();
		const source = new EventEmitter();
		const watch = new WarningWatch(target, source);

		watch.start();
		target.error('first');
		source.emit('warning', deprecation('second'));
		target.warn('third');

		expect(watch.stop()).toEqual([
			'console.error: first',
			'process warning: DeprecationWarning: second',
			'console.warn: third'
		]);
	});

	it('puts the console back and stops listening on stop', () => {
		const { target, original } = madeConsole();
		const source = new EventEmitter();
		const watch = new WarningWatch(target, source);

		watch.start();
		const during = { ...target };
		const listening = source.listenerCount('warning');
		watch.stop();

		expect(during.warn).not.toBe(original.warn);
		expect(during.error).not.toBe(original.error);
		expect(listening).toBe(1);
		expect(target).toEqual(original);
		expect(source.listenerCount('warning')).toBe(0);
	});

	it('gives nothing that was logged after stop, or in an earlier test', () => {
		const { target } = madeConsole();
		const source = new EventEmitter();
		const watch = new WarningWatch(target, source);

		watch.start();
		target.warn('in the first test');
		watch.stop();
		target.warn('between the tests');
		source.emit('warning', deprecation('between the tests'));
		watch.start();

		expect(watch.stop()).toEqual([]);
	});

	it('leaves out a warning that the test expects with a spy, and takes the spy away', () => {
		const { target, original, reached } = madeConsole();
		const watch = new WarningWatch(target, new EventEmitter());

		watch.start();
		vi.spyOn(target, 'warn').mockImplementation(() => undefined);
		target.warn('expected');
		const logged = watch.stop();

		expect(logged).toEqual([]);
		expect(reached).toEqual([]);
		expect(vi.isMockFunction(target.warn)).toBe(false);
		expect(target).toEqual(original);
	});

	it('counts a warning once when vi.restoreAllMocks() brought its method back after a test', () => {
		const { target, original, reached } = madeConsole();
		const watch = new WarningWatch(target, new EventEmitter());

		watch.start();
		vi.spyOn(target, 'warn').mockImplementation(() => undefined);
		watch.stop();
		vi.restoreAllMocks();
		target.warn('between the tests');
		watch.start();
		target.warn('in the next test');
		const logged = watch.stop();

		expect(logged).toEqual(['console.warn: in the next test']);
		expect(reached).toEqual([
			['warn', 'between the tests'],
			['warn', 'in the next test']
		]);
		expect(target).toEqual(original);
	});

	it('leaves a spy alone that came between two tests', () => {
		const { target } = madeConsole();
		const watch = new WarningWatch(target, new EventEmitter());

		watch.start();
		watch.stop();
		const spy = vi.spyOn(target, 'warn').mockImplementation(() => undefined);
		watch.start();
		watch.stop();
		const after = target.warn;
		spy.mockRestore();

		expect(after).toBe(spy);
	});

	it('leaves a spy alone that was there before the test', () => {
		const { target, original } = madeConsole();
		const watch = new WarningWatch(target, new EventEmitter());
		const spy = vi.spyOn(target, 'warn').mockImplementation(() => undefined);

		watch.start();
		target.warn('expected by the whole file');
		target.error('not expected');
		const logged = watch.stop();
		const after = target.warn;
		spy.mockRestore();

		expect(logged).toEqual(['console.error: not expected']);
		expect(after).toBe(spy);
		expect(target).toEqual(original);
	});

	it('does nothing on stop when it was not started', () => {
		const { target, original } = madeConsole();
		const watch = new WarningWatch(target, new EventEmitter());

		expect(watch.stop()).toEqual([]);
		expect(target).toEqual(original);
	});

	it('stays one watch when it is started twice with both methods mocked', () => {
		const { target } = madeConsole();
		const source = new EventEmitter();
		const watch = new WarningWatch(target, source);
		vi.spyOn(target, 'warn').mockImplementation(() => undefined);
		vi.spyOn(target, 'error').mockImplementation(() => undefined);

		watch.start();
		watch.start();
		const listening = source.listenerCount('warning');
		watch.stop();

		expect(listening).toBe(1);
	});

	it('stays one watch when it is started twice', () => {
		const { target, original, reached } = madeConsole();
		const source = new EventEmitter();
		const watch = new WarningWatch(target, source);

		watch.start();
		watch.start();
		target.warn('once');
		const logged = watch.stop();

		expect(logged).toEqual(['console.warn: once']);
		expect(reached).toEqual([['warn', 'once']]);
		expect(target).toEqual(original);
		expect(source.listenerCount('warning')).toBe(0);
	});
});

describe('assertQuiet', { tags: ['small'] }, () => {
	it('accepts a test that logged nothing', () => {
		expect(() => {
			assertQuiet([]);
		}).not.toThrow();
	});

	it('fails with every line the test logged', () => {
		expect(() => {
			assertQuiet(['console.warn: a', 'console.error: b']);
		}).toThrow(
			'the test logged 2 warning(s) or error(s); fix the cause, or expect it with a spy:\n' +
				'  - console.warn: a\n' +
				'  - console.error: b'
		);
	});
});
