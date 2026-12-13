// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The guard's own logic, with a guard these tests install themselves. They
// are tagged `medium` where they install it: the setup file leaves a medium
// test alone, so only the guard under test is in place.

import childProcess, { exec, execFile, fork, spawn } from 'node:child_process';
import dgram from 'node:dgram';
import { mkdtempSync, rmSync } from 'node:fs';
import net from 'node:net';
import { once } from 'node:events';
import { tmpdir } from 'node:os';
import path from 'node:path';
import timers from 'node:timers';
import timersPromises from 'node:timers/promises';
import workerThreads, { Worker } from 'node:worker_threads';
import { describe, expect, it, vi } from 'vitest';
import { assertReported, isLocalPipe, SmallGuard, SmallTestViolation } from './small-guard.ts';

const ADVICE = 'mark the test medium, or use a test double';

// A reference taken before any guard is in place, as code under test may hold one.
const keptSpawn = spawn;

/** What the guard replaces, as it is right now. */
function guardedCalls(): unknown[] {
	return [
		globalThis.setTimeout,
		globalThis.setInterval,
		timers.setTimeout,
		timers.setInterval,
		timersPromises.setTimeout,
		timersPromises.setInterval,
		Object.hasOwn(timersPromises.scheduler, 'wait'),
		Atomics.wait,
		Atomics.waitAsync,
		Reflect.get(childProcess.ChildProcess.prototype, 'spawn'),
		childProcess.spawn,
		childProcess.exec,
		childProcess.execFile,
		childProcess.fork,
		childProcess.spawnSync,
		childProcess.execSync,
		childProcess.execFileSync,
		spawn,
		// eslint-disable-next-line @typescript-eslint/unbound-method -- only compared, not called
		net.Socket.prototype.connect,
		// eslint-disable-next-line @typescript-eslint/unbound-method -- only compared, not called
		net.Server.prototype.listen,
		dgram.createSocket,
		globalThis.fetch,
		workerThreads.Worker,
		Worker
	];
}

type Listen = (this: net.Server, port: number, host: string) => net.Server;
type Connect = (this: net.Socket, port: number, host: string) => net.Socket;

const shared = new Int32Array(new SharedArrayBuffer(4));
const node = process.execPath;

/** A prohibited action, and what the guard says it refused. */
const PROHIBITED: readonly (readonly [name: string, action: () => unknown, refused: string])[] = [
	['a real timer', () => setTimeout(() => undefined, 0), 'waited on a real timer (setTimeout)'],
	[
		'a repeating real timer',
		() => setInterval(() => undefined, 1000),
		'waited on a real timer (setInterval)'
	],
	[
		'a real timer of node:timers',
		() => timers.setTimeout(() => undefined, 0),
		'waited on a real timer (setTimeout) from node:timers'
	],
	[
		'a repeating real timer of node:timers',
		() => timers.setInterval(() => undefined, 1000),
		'waited on a real timer (setInterval) from node:timers'
	],
	[
		'a real timer of node:timers/promises',
		() => timersPromises.setTimeout(1),
		'waited on a real timer (setTimeout) from node:timers/promises'
	],
	[
		'a repeating real timer of node:timers/promises',
		() => timersPromises.setInterval(1000),
		'waited on a real timer (setInterval) from node:timers/promises'
	],
	[
		'a wait of the scheduler',
		() => timersPromises.scheduler.wait(1),
		'waited on a real timer (scheduler.wait)'
	],
	['a blocking wait', () => Atomics.wait(shared, 0, 0, 1), 'blocked the thread (Atomics.wait)'],
	[
		'a wait on shared memory',
		() => Atomics.waitAsync(shared, 0, 0, 1),
		'waited on shared memory (Atomics.waitAsync)'
	],
	[
		'a child process',
		() => spawn(node, ['--version']),
		'started a child process (child_process.spawn)'
	],
	[
		'a child process through a reference taken earlier',
		() => keptSpawn(node, ['--version']),
		'started a child process (node:child_process)'
	],
	[
		'a child process in a shell',
		() => exec('exit 0'),
		'started a child process (child_process.exec)'
	],
	[
		'a child process from a file',
		() => execFile(node, ['--version']),
		'started a child process (child_process.execFile)'
	],
	[
		'a forked process',
		() => fork(new URL(import.meta.url)),
		'started a child process (child_process.fork)'
	],
	[
		'a child process it waits for',
		() => childProcess.spawnSync(node, ['--version']),
		'started a child process (child_process.spawnSync)'
	],
	[
		'a child process in a shell it waits for',
		() => childProcess.execSync('exit 0'),
		'started a child process (child_process.execSync)'
	],
	[
		'a child process from a file it waits for',
		() => childProcess.execFileSync(node, ['--version']),
		'started a child process (child_process.execFileSync)'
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
		'a datagram socket',
		() => dgram.createSocket('udp4'),
		'opened a network socket (dgram.createSocket)'
	],
	[
		'a thread',
		() => new Worker(new URL(import.meta.url)),
		'started a thread (worker_threads.Worker)'
	]
];

/** Install `guard`, do `action`, uninstall: what was thrown, and the violations. */
function refusedBy(guard: SmallGuard, action: () => unknown): [unknown, SmallTestViolation[]] {
	let thrown: unknown;
	guard.install();
	try {
		action();
	} catch (error) {
		thrown = error;
	}
	return [thrown, guard.uninstall()];
}

describe('SmallGuard', { tags: ['medium'] }, () => {
	it.each(PROHIBITED)('refuses %s and remembers the violation', (_name, action, refused) => {
		const [thrown, violations] = refusedBy(new SmallGuard(), action);

		expect(thrown).toBeInstanceOf(SmallTestViolation);
		expect(thrown).toHaveProperty('message', `small test ${refused}; ${ADVICE}`);
		expect(violations).toEqual([thrown]);
	});

	it('gives a violation once', () => {
		const guard = new SmallGuard();
		refusedBy(guard, () => setTimeout(() => undefined, 0));

		guard.install();

		expect(guard.uninstall()).toEqual([]);
	});

	it('puts every replaced call back on uninstall', () => {
		const guard = new SmallGuard();
		const before = guardedCalls();

		guard.install();
		const during = guardedCalls();
		guard.uninstall();

		expect(guardedCalls()).toEqual(before);
		during.forEach((call, index) => {
			expect(call, `guarded call ${String(index)}`).not.toBe(before[index]);
		});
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
		vi.useRealTimers();
		const violations = guard.uninstall();

		expect(calls).toEqual(['interval', 'timeout']);
		expect(violations).toEqual([]);
	});

	it('leaves fake timers on that the test left on, and the real timers come back after them', () => {
		const guard = new SmallGuard();
		const before = guardedCalls();

		guard.install();
		vi.useFakeTimers();
		const violations = guard.uninstall();
		const stillFake = vi.isFakeTimers();
		vi.useRealTimers();
		const timer = setTimeout(() => undefined, 0);
		clearTimeout(timer);
		guard.install();
		guard.uninstall();

		expect(violations).toEqual([]);
		expect(stillFake).toBe(true);
		expect(guardedCalls()).toEqual(before);
	});

	it('leaves fake timers alone that were on before the test', () => {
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

	it.each([
		['node:timers', () => timers.setTimeout(() => undefined, 0)],
		['node:timers/promises', () => timersPromises.setTimeout(1)],
		['the scheduler', () => timersPromises.scheduler.wait(1)]
	])('refuses a real timer of %s under fake timers from before the test', (_name, action) => {
		vi.useFakeTimers();
		try {
			const [thrown, violations] = refusedBy(new SmallGuard(), action);

			expect(thrown).toBeInstanceOf(SmallTestViolation);
			expect(violations).toEqual([thrown]);
		} finally {
			vi.useRealTimers();
		}
	});

	it('refuses a real timer when only the clock was faked before the test', () => {
		vi.useFakeTimers({ toFake: ['Date'] });
		try {
			const [thrown, violations] = refusedBy(new SmallGuard(), () =>
				setTimeout(() => undefined, 0)
			);

			expect(thrown).toBeInstanceOf(SmallTestViolation);
			expect(violations).toEqual([thrown]);
		} finally {
			vi.useRealTimers();
		}
	});

	it('leaves a test double alone that was in place before the test', async () => {
		const guard = new SmallGuard();
		const before = guardedCalls();
		const double = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('from the double'));

		guard.install();
		try {
			const response = await fetch('http://127.0.0.1:59999/');
			const violations = guard.uninstall();

			expect(await response.text()).toBe('from the double');
			expect(violations).toEqual([]);
			expect(globalThis.fetch).toBe(double);
		} finally {
			guard.uninstall();
			double.mockRestore();
		}
		expect(guardedCalls()).toEqual(before);
	});

	it('leaves a test double in place that the test left behind, and nothing of the guard after it', async () => {
		const guard = new SmallGuard();
		const before = guardedCalls();

		guard.install();
		const double = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('from the double'));
		const response = await fetch('http://127.0.0.1:59999/');
		const violations = guard.uninstall();
		const left = globalThis.fetch;
		double.mockRestore();
		guard.install();
		guard.uninstall();

		expect(await response.text()).toBe('from the double');
		expect(violations).toEqual([]);
		expect(left).toBe(double);
		expect(guardedCalls()).toEqual(before);
	});

	it('passes a call on when a replaced function comes back after the test', async () => {
		const guard = new SmallGuard();

		guard.install();
		const replaced = {
			setTimeout: globalThis.setTimeout,
			spawnSync: childProcess.spawnSync,
			Worker: workerThreads.Worker,
			// eslint-disable-next-line @typescript-eslint/unbound-method -- called with a server as `this`
			listen: net.Server.prototype.listen as Listen,
			// eslint-disable-next-line @typescript-eslint/unbound-method -- called with a socket as `this`
			connect: net.Socket.prototype.connect as Connect
		};
		guard.uninstall();

		const timer = replaced.setTimeout(() => undefined, 0);
		clearTimeout(timer);
		const version = replaced.spawnSync(node, ['--version']);
		const worker = new replaced.Worker('', { eval: true });
		await once(worker, 'exit');
		const server = net.createServer();
		replaced.listen.call(server, 0, '127.0.0.1');
		await once(server, 'listening');
		const connected = once(server, 'connection');
		const client = new net.Socket();
		replaced.connect.call(client, (server.address() as net.AddressInfo).port, '127.0.0.1');
		await connected;
		client.destroy();
		server.close();
		await once(server, 'close');
		guard.install();

		expect(guard.uninstall()).toEqual([]);
		expect(version.status).toBe(0);
		expect(worker).toBeInstanceOf(Worker);
	});

	it('refuses again when a replaced function came back before a later test, and takes it away', () => {
		const guard = new SmallGuard();
		const before = guardedCalls();

		guard.install();
		const replaced = globalThis.setTimeout;
		guard.uninstall();
		// What vi.unstubAllGlobals() or vi.restoreAllMocks() does with a stub the test left behind.
		globalThis.setTimeout = replaced;
		try {
			const [thrown, violations] = refusedBy(guard, () => setTimeout(() => undefined, 0));

			expect(thrown).toBeInstanceOf(SmallTestViolation);
			expect(violations).toEqual([thrown]);
			expect(guardedCalls()).toEqual(before);
		} finally {
			globalThis.setTimeout = before[0] as typeof setTimeout;
		}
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
