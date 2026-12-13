// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The guard's own logic, with a guard these tests install themselves. They
// are tagged `medium` where they install it: the setup file leaves a medium
// test alone, so only the guard under test is in place.

import childProcess, { spawn } from 'node:child_process';
import dgram from 'node:dgram';
import { mkdtempSync, rmSync } from 'node:fs';
import net from 'node:net';
import { once } from 'node:events';
import { tmpdir } from 'node:os';
import path from 'node:path';
import timersPromises from 'node:timers/promises';
import workerThreads, { Worker } from 'node:worker_threads';
import { describe, expect, it, vi } from 'vitest';
import { assertReported, isLocalPipe, SmallGuard, SmallTestViolation } from './small-guard.ts';

const ADVICE = 'mark the test medium, or use a test double';

/** What the guard replaces, as it is right now. */
function guardedCalls(): unknown[] {
	return [
		globalThis.setTimeout,
		globalThis.setInterval,
		globalThis.fetch,
		timersPromises.setTimeout,
		Object.hasOwn(timersPromises.scheduler, 'wait'),
		childProcess.spawn,
		childProcess.spawnSync,
		spawn,
		workerThreads.Worker,
		Worker,
		// eslint-disable-next-line @typescript-eslint/unbound-method -- only compared, not called
		net.Socket.prototype.connect,
		// eslint-disable-next-line @typescript-eslint/unbound-method -- only compared, not called
		net.Server.prototype.listen,
		dgram.createSocket
	];
}

/** A prohibited action, and what the guard says it refused. */
const PROHIBITED: readonly (readonly [name: string, action: () => unknown, refused: string])[] = [
	['a real timer', () => setTimeout(() => undefined, 0), 'waited on a real timer (setTimeout)'],
	[
		'a child process',
		() => spawn(process.execPath, ['--version']),
		'started a child process (child_process.spawn)'
	],
	['a network request', () => fetch('http://127.0.0.1:59999/'), 'opened a network socket (fetch)'],
	[
		'a network connection',
		() => net.connect(59999, '127.0.0.1'),
		'opened a network socket (net.Socket.connect)'
	],
	[
		'a listening network socket',
		() => net.createServer().listen(0, '127.0.0.1'),
		'opened a listening network socket (net.Server.listen)'
	],
	[
		'a thread',
		() => new Worker(new URL(import.meta.url)),
		'started a thread (worker_threads.Worker)'
	]
];

describe('SmallGuard', { tags: ['medium'] }, () => {
	it.each(PROHIBITED)('refuses %s and remembers the violation', (_name, action, refused) => {
		const guard = new SmallGuard();
		let thrown: unknown;

		guard.install();
		try {
			action();
		} catch (error) {
			thrown = error;
		}
		const violations = guard.uninstall();

		expect(thrown).toBeInstanceOf(SmallTestViolation);
		expect(thrown).toHaveProperty('message', `small test ${refused}; ${ADVICE}`);
		expect(violations).toEqual([thrown]);
	});

	it('puts every replaced call back on uninstall', () => {
		const guard = new SmallGuard();
		const before = guardedCalls();

		guard.install();
		const during = guardedCalls();
		guard.uninstall();

		expect(guardedCalls()).toEqual(before);
		during.forEach((call, index) => {
			expect(call).not.toBe(before[index]);
		});
	});

	it('takes fake timers away on uninstall, so they cannot bring a replaced timer back', () => {
		const guard = new SmallGuard();
		const before = guardedCalls();

		guard.install();
		vi.useFakeTimers();
		guard.uninstall();

		expect(vi.isFakeTimers()).toBe(false);
		expect(guardedCalls()).toEqual(before);
	});

	it('lets a test use fake timers it turns on itself', async () => {
		const guard = new SmallGuard();
		const calls: string[] = [];

		guard.install();
		vi.useFakeTimers();
		setTimeout(() => calls.push('timeout'), 1000);
		const interval = setInterval(() => calls.push('interval'), 600);
		vi.advanceTimersByTime(600);
		clearInterval(interval);
		await vi.advanceTimersByTimeAsync(400);
		const violations = guard.uninstall();

		expect(calls).toEqual(['interval', 'timeout']);
		expect(violations).toEqual([]);
	});

	it('leaves the timers alone when fake timers were on before the test', () => {
		const guard = new SmallGuard();
		const calls: string[] = [];
		const before = guardedCalls();

		vi.useFakeTimers();
		const fake = globalThis.setTimeout;
		guard.install();
		try {
			setTimeout(() => calls.push('timeout'), 1000);
			vi.advanceTimersByTime(1000);
			const violations = guard.uninstall();

			expect(calls).toEqual(['timeout']);
			expect(violations).toEqual([]);
			expect(vi.isFakeTimers()).toBe(true);
			expect(globalThis.setTimeout).toBe(fake);
		} finally {
			guard.uninstall();
			vi.useRealTimers();
		}
		expect(guardedCalls()).toEqual(before);
	});

	it('does nothing on uninstall when it was not installed', () => {
		const guard = new SmallGuard();

		vi.useFakeTimers();
		try {
			expect(guard.uninstall()).toEqual([]);
			expect(vi.isFakeTimers()).toBe(true);
		} finally {
			vi.useRealTimers();
		}
	});

	it('gives no violations when nothing was refused', () => {
		const guard = new SmallGuard();

		guard.install();

		expect(guard.uninstall()).toEqual([]);
	});

	it('lets a local pipe through', async () => {
		const directory = mkdtempSync(path.join(tmpdir(), 'small-guard-'));
		const pipe = path.join(directory, 'pipe');
		const guard = new SmallGuard();
		const server = net.createServer();

		guard.install();
		try {
			server.listen(pipe);
			await once(server, 'listening');
			const connected = once(server, 'connection');
			const client = net.connect(pipe);
			await connected;
			client.destroy();
			server.close();
			await once(server, 'close');
		} finally {
			const violations = guard.uninstall();
			rmSync(directory, { recursive: true, force: true });
			expect(violations).toEqual([]);
		}
	});
});

describe('isLocalPipe', { tags: ['small'] }, () => {
	it.each([
		['a path', ['/run/app.sock'], true],
		['a path in options', [{ path: '/run/app.sock' }], true],
		["node:net's own normalised arguments", [[{ path: '/run/app.sock' }, null]], true],
		['a port number', [8080], false],
		['a port number in a string', ['8080'], false],
		['a port in options', [{ port: 8080, host: 'localhost' }], false],
		["an HTTP agent's options, with a path that is null", [{ port: 80, path: null }], false],
		['an empty path', [{ path: '' }], false],
		['no arguments', [], false]
	])('says of %s: %j is %s', (_name, args, expected) => {
		expect(isLocalPipe(args)).toBe(expected);
	});
});

describe('assertReported', { tags: ['small'] }, () => {
	const violation = new SmallTestViolation('opened a network socket (fetch)');

	it('accepts a test without violations', () => {
		expect(() => {
			assertReported([], undefined);
		}).not.toThrow();
	});

	it('accepts a violation that is among the errors of the test', () => {
		expect(() => {
			assertReported([violation], [{ message: 'another error' }, violation]);
		}).not.toThrow();
	});

	it.each([
		['the test passed', undefined],
		['the test failed on something else', [{ message: 'another error' }]]
	])('fails for a violation that the code under test caught, when %s', (_name, errors) => {
		expect(() => {
			assertReported([violation], errors);
		}).toThrow(
			`the code under test caught the guard's error, but a small test opened a network socket (fetch); ${ADVICE}`
		);
	});
});
