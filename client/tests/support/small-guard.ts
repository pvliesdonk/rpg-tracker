// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The guard that fails a test tagged `small` when it leaves one process and
// one thread. `small-guard.setup.ts` puts it around every small test.
//
// A small test may not wait on a real timer, start a child process, open a
// network socket or start a worker thread. While a small test runs (its
// beforeEach hooks, its body and its afterEach hooks), the real functions
// that do those things are replaced with ones that throw, naming the action
// and the remedy. A violation is also remembered and reported after the
// test, so code under test that catches the error cannot hide it. Tests with
// another size are not affected.
//
// Only a real function is replaced. A test double that is in place before
// the test starts (fake timers or a spy from a `beforeAll`) stays as it is.
// After the test the real function is put back where its replacement still
// is. Where the test left a double of its own on top (fake timers, a spy, a
// stubbed global), that double stays, and whatever restores it later brings
// the replacement back: outside a small test a replacement passes the call
// on to the real function, and inside one it refuses.
//
// It does not see (#53):
//
// - disk access;
// - a reference taken before the test started (`const run = spawnSync`, a
//   Worker class, `setTimeout`); `spawn`, `exec`, `execFile`, `fork`, sockets
//   and `fetch` are caught even then, because they are stopped further down;
// - code that runs outside a single test: module top level and `beforeAll`;
// - an action the code under test puts off until after the test has ended:
//   it passes unseen, or is refused in a later small test, which then fails;
// - DNS queries, `setImmediate`, and a loop that spins until a time has passed;
// - a wait inside Vitest itself (`vi.waitFor`, `expect.poll`): Vitest keeps
//   its own reference to the real timers;
// - a real timer in a test that started with fake timers on (from a
//   `beforeAll`) and turned them off itself;
// - tests that run concurrently in one file (`test.concurrent`): the guard is
//   one set of module-level replacements.
//
// A test with `retry` can also pass a refusal that its code caught (#55).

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

/** One function the guard replaces: where it lives, the real one, and its replacement. */
interface Replaced {
	readonly owner: object;
	readonly name: string;
	/** The owner's own property, or undefined where the function is inherited. */
	readonly own: PropertyDescriptor | undefined;
	readonly real: unknown;
	readonly replacement: unknown;
}

/**
 * The replacements for small tests: put in place by install(), taken away by
 * uninstall(). The real functions are the ones in place when it is made.
 */
export class SmallGuard {
	readonly #replaced: Replaced[] = [];
	#installed = false;
	#violations: SmallTestViolation[] = [];

	constructor() {
		this.#guardTimers();
		this.#guardProcesses();
		this.#guardSockets();
		this.#guardThreads();
	}

	/** Replace every real prohibited call with one that throws a SmallTestViolation. */
	install(): void {
		this.#installed = true;
		for (const { owner, name, own, real, replacement } of this.#replaced) {
			if (Reflect.get(owner, name) === real) {
				Object.defineProperty(owner, name, {
					configurable: true,
					enumerable: own?.enumerable ?? false,
					writable: true,
					value: replacement
				});
			}
		}
		// Make `import { spawn } from 'node:child_process'` see the replacements.
		syncBuiltinESMExports();
	}

	/** Put back what is still replaced, and give the violations since install(). */
	uninstall(): SmallTestViolation[] {
		this.#installed = false;
		for (const { owner, name, own, replacement } of this.#replaced) {
			if (Reflect.get(owner, name) === replacement) {
				if (own === undefined) {
					Reflect.deleteProperty(owner, name);
				} else {
					Object.defineProperty(owner, name, own);
				}
			}
		}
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

	/**
	 * Have the function `owner[name]` replaced with one that refuses `action`
	 * while the guard is installed, except for arguments that are `allowed`.
	 */
	#refuseCall(
		owner: object,
		name: string,
		action: string,
		allowed: (args: readonly unknown[]) => boolean = () => false
	): void {
		const real = Reflect.get(owner, name) as AnyFunction;
		const installed = (): boolean => this.#installed;
		const refuse = this.#refuse;
		const replacement = function (this: unknown, ...args: unknown[]): unknown {
			if (installed() && !allowed(args)) {
				return refuse(action);
			}
			return Reflect.apply(real, this, args);
		};
		const own = Object.getOwnPropertyDescriptor(owner, name);
		this.#replaced.push({ owner, name, own, real, replacement });
	}

	#guardTimers(): void {
		for (const name of ['setTimeout', 'setInterval']) {
			const action = `waited on a real timer (${name})`;
			this.#refuseCall(globalThis, name, action);
			this.#refuseCall(timers, name, `${action} from node:timers`);
			this.#refuseCall(timersPromises, name, `${action} from node:timers/promises`);
		}
		this.#refuseCall(timersPromises.scheduler, 'wait', 'waited on a real timer (scheduler.wait)');
		this.#refuseCall(Atomics, 'wait', 'blocked the thread (Atomics.wait)');
		this.#refuseCall(Atomics, 'waitAsync', 'waited on shared memory (Atomics.waitAsync)');
	}

	#guardProcesses(): void {
		// spawn, exec, execFile and fork all start their process through this method,
		// so it also stops a caller that kept a reference to one of them.
		const kept = 'started a child process (node:child_process)';
		this.#refuseCall(childProcess.ChildProcess.prototype, 'spawn', kept);
		for (const name of ['spawn', 'exec', 'execFile', 'fork']) {
			this.#refuseCall(childProcess, name, `started a child process (child_process.${name})`);
		}
		// The synchronous starters do not go through ChildProcess.
		for (const name of ['spawnSync', 'execSync', 'execFileSync']) {
			this.#refuseCall(childProcess, name, `started a child process (child_process.${name})`);
		}
	}

	#guardSockets(): void {
		const connect = 'opened a network socket (net.Socket.connect)';
		const listen = 'opened a listening network socket (net.Server.listen)';
		this.#refuseCall(net.Socket.prototype, 'connect', connect, isLocalPipe);
		this.#refuseCall(net.Server.prototype, 'listen', listen, isLocalPipe);
		this.#refuseCall(dgram, 'createSocket', 'opened a network socket (dgram.createSocket)');
		this.#refuseCall(globalThis, 'fetch', 'opened a network socket (fetch)');
	}

	#guardThreads(): void {
		const RealWorker = workerThreads.Worker;
		const installed = (): boolean => this.#installed;
		const refuse = this.#refuse;
		// Called with `new`: the worker it returns is the result of the `new`.
		const replacement = function (
			...args: ConstructorParameters<typeof workerThreads.Worker>
		): workerThreads.Worker {
			if (installed()) {
				return refuse('started a thread (worker_threads.Worker)');
			}
			return new RealWorker(...args);
		};
		const own = Object.getOwnPropertyDescriptor(workerThreads, 'Worker');
		this.#replaced.push({
			owner: workerThreads,
			name: 'Worker',
			own,
			real: RealWorker,
			replacement
		});
	}
}

// Vitest builds its fake-timer machinery on first use, and probes the real
// setTimeout while doing so. Build it now, before any guard is in place.
vi.isFakeTimers();
