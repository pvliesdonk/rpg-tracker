// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The guard that fails a test tagged `small` when it leaves one process and
// one thread. `small-guard.setup.ts` puts it around every small test.
//
// A small test may not wait on a real timer, start a child process, open a
// network socket or start a worker thread. While a small test runs (its own
// beforeEach hooks, its body and its afterEach hooks), the calls that do
// those things are replaced with ones that throw, naming the action and the
// remedy. A violation is also remembered and reported after the test, so
// code under test that catches the error cannot hide it. Everything is
// restored when the test ends, passed or failed. Tests with another size are
// not affected.
//
// It does not see:
//
// - disk access;
// - a reference taken before the test started (`const run = spawnSync`, a
//   Worker class, `setTimeout`); `spawn`, `exec`, `execFile`, `fork`, sockets
//   and `fetch` are caught even then, because they are stopped further down;
// - code that runs outside a single test: module top level and `beforeAll`;
// - an action the code under test puts off until after the test has ended;
// - DNS queries, `setImmediate`, and a loop that spins until a time has passed;
// - a real timer in a test that started with fake timers on (from `beforeAll`)
//   and turned them off itself: the timers of such a test are left alone;
// - tests that run concurrently in one file (`test.concurrent`): the guard is
//   one set of module-level replacements.

import childProcess from 'node:child_process';
import dgram from 'node:dgram';
import { syncBuiltinESMExports } from 'node:module';
import net from 'node:net';
import timers from 'node:timers';
import timersPromises from 'node:timers/promises';
import workerThreads from 'node:worker_threads';
import { vi } from 'vitest';

const ADVICE = 'mark the test medium, or use a test double';

/** The error a small test gets for a prohibited action. */
export class SmallTestViolation extends Error {
	constructor(action: string) {
		super(`small test ${action}; ${ADVICE}`);
		this.name = 'SmallTestViolation';
	}
}

type Restore = () => void;
type Refuse = (action: string) => never;
type AnyFunction = (...args: never[]) => unknown;

/**
 * Whether the arguments of connect() or listen() name a local pipe, not the
 * network. A pipe is a path: a string that is not a port number, or an
 * options object whose `path` is a string. (HTTP agents pass `path: null`
 * beside a host and a port.)
 */
export function isLocalPipe(args: readonly unknown[]): boolean {
	let [first] = args;
	if (Array.isArray(first)) {
		[first] = first as unknown[]; // node:net's own normalised [options, callback]
	}
	if (typeof first === 'string') {
		return Number.isNaN(Number(first));
	}
	if (typeof first !== 'object' || first === null || !('path' in first)) {
		return false;
	}
	return typeof first.path === 'string' && first.path !== '';
}

/**
 * Fail when the code under test caught a violation: one that is not among
 * the `errors` the test ended with.
 */
export function assertReported(
	violations: readonly SmallTestViolation[],
	errors: readonly { readonly message: string }[] | undefined
): void {
	const reported = new Set((errors ?? []).map((error) => error.message));
	const hidden = violations.filter((violation) => !reported.has(violation.message));
	if (hidden.length > 0) {
		throw new Error(
			`the code under test caught the guard's error, but a ${hidden.map((violation) => violation.message).join('; a ')}`
		);
	}
}

/** The replacements for one test: put in place by install(), taken away by uninstall(). */
export class SmallGuard {
	#installed = false;
	#fakeTimersBefore = false;
	#restores: Restore[] = [];
	#violations: SmallTestViolation[] = [];

	/** Replace every prohibited call with one that throws a SmallTestViolation. */
	install(): void {
		this.#installed = true;
		// Fake timers that are already on belong to the test file (a beforeAll):
		// the timer functions are fake ones then, and stay as they are.
		this.#fakeTimersBefore = vi.isFakeTimers();
		if (!this.#fakeTimersBefore) {
			this.#guardTimers();
		}
		this.#refuseCall(Atomics, 'wait', 'blocked the thread (Atomics.wait)');
		this.#guardProcesses();
		this.#guardSockets();
		this.#guardThreads();
		// Make `import { spawn } from 'node:child_process'` see the replacements.
		syncBuiltinESMExports();
	}

	/** Put everything back, and give the violations since install(). */
	uninstall(): SmallTestViolation[] {
		if (!this.#installed) {
			return [];
		}
		this.#installed = false;
		// Fake timers that the test turned on remember the guarded functions as
		// the "real" ones: take them away first, so that a later
		// vi.useRealTimers() cannot bring the guard back.
		if (!this.#fakeTimersBefore && vi.isFakeTimers()) {
			vi.useRealTimers();
		}
		for (const restore of this.#restores.reverse()) {
			restore();
		}
		this.#restores = [];
		syncBuiltinESMExports();
		const violations = this.#violations;
		this.#violations = [];
		return violations;
	}

	readonly #refuse: Refuse = (action) => {
		const violation = new SmallTestViolation(action);
		this.#violations.push(violation);
		throw violation;
	};

	/** Replace `owner[name]` until uninstall(); `name` may be inherited. */
	#replace<T extends object, K extends keyof T>(owner: T, name: K, replacement: T[K]): void {
		const own = Object.getOwnPropertyDescriptor(owner, name);
		Object.defineProperty(owner, name, {
			configurable: true,
			enumerable: own?.enumerable ?? false,
			writable: true,
			value: replacement
		});
		this.#restores.push(() => {
			if (own === undefined) {
				Reflect.deleteProperty(owner, name);
			} else {
				Object.defineProperty(owner, name, own);
			}
		});
	}

	/** Replace the function `owner[name]` with one that refuses `action`. */
	#refuseCall<T extends object>(owner: T, name: keyof T & string, action: string): void {
		const refuse = this.#refuse;
		const refused = (() => refuse(action)) as T[keyof T & string];
		this.#replace(owner, name, refused);
	}

	#guardTimers(): void {
		for (const name of ['setTimeout', 'setInterval'] as const) {
			const action = `waited on a real timer (${name})`;
			this.#refuseCall(globalThis, name, action);
			this.#refuseCall(timers, name, `${action} from node:timers`);
			this.#refuseCall(timersPromises, name, `${action} from node:timers/promises`);
		}
		this.#refuseCall(timersPromises.scheduler, 'wait', 'waited on a real timer (scheduler.wait)');
	}

	#guardProcesses(): void {
		// spawn, exec, execFile and fork all start their process through this method,
		// so it also stops a caller that kept a reference to one of them.
		this.#refuseCall(
			childProcess.ChildProcess.prototype as unknown as Record<'spawn', AnyFunction>,
			'spawn',
			'started a child process (node:child_process)'
		);
		for (const name of ['spawn', 'exec', 'execFile', 'fork'] as const) {
			this.#refuseCall(childProcess, name, `started a child process (child_process.${name})`);
		}
		// The synchronous starters do not go through ChildProcess.
		for (const name of ['spawnSync', 'execSync', 'execFileSync'] as const) {
			this.#refuseCall(childProcess, name, `started a child process (child_process.${name})`);
		}
	}

	#guardSockets(): void {
		const refuse = this.#refuse;

		// eslint-disable-next-line @typescript-eslint/unbound-method -- called with the socket as `this`
		const connect = net.Socket.prototype.connect as AnyFunction;
		const guardedConnect = function (this: net.Socket, ...args: unknown[]): unknown {
			if (isLocalPipe(args)) {
				return connect.apply(this, args as never[]);
			}
			return refuse('opened a network socket (net.Socket.connect)');
		};
		this.#replace(net.Socket.prototype, 'connect', guardedConnect as net.Socket['connect']);

		// eslint-disable-next-line @typescript-eslint/unbound-method -- called with the server as `this`
		const listen = net.Server.prototype.listen as AnyFunction;
		const guardedListen = function (this: net.Server, ...args: unknown[]): unknown {
			if (isLocalPipe(args)) {
				return listen.apply(this, args as never[]);
			}
			return refuse('opened a listening network socket (net.Server.listen)');
		};
		this.#replace(net.Server.prototype, 'listen', guardedListen as net.Server['listen']);

		this.#refuseCall(dgram, 'createSocket', 'opened a network socket (dgram.createSocket)');
		this.#refuseCall(globalThis, 'fetch', 'opened a network socket (fetch)');
	}

	#guardThreads(): void {
		const refuse = this.#refuse;
		const RefusedWorker = function (): never {
			return refuse('started a thread (worker_threads.Worker)');
		};
		this.#replace(workerThreads, 'Worker', RefusedWorker as unknown as typeof workerThreads.Worker);
	}
}

// Vitest builds its fake-timer machinery on first use, and probes the real
// setTimeout while doing so. Build it now, before any guard is in place.
vi.isFakeTimers();
