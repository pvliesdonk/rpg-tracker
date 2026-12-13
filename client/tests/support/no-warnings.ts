// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The watch that fails a test which logs a warning or an error.
// `no-warnings.setup.ts` puts it around every test.
//
// While a test runs, `console.warn` and `console.error` still print, and what
// they were given is remembered; the test fails after it ends with every line.
// Svelte's runtime warnings arrive through `console.warn`, so they fail the
// test as well. A warning of the Node process (a deprecation, for example) is
// counted too.
//
// A test that expects a warning replaces the method for itself, which takes
// it out of the watch:
//
//     vi.spyOn(console, 'warn').mockImplementation(() => undefined);
//
// A spy that only listens (no `mockImplementation`) still passes the call on,
// and the test fails. A method that is a mock before the test starts (from a
// `beforeAll`) is left alone.
//
// It does not see:
//
// - a warning logged outside a single test: module top level and `beforeAll`;
// - a warning of the process that the test did not wait for: Node emits it on
//   the next tick, so it counts for the test that runs when it arrives;
// - output that does not pass through `console.warn` or `console.error`;
// - tests that run concurrently in one file (`test.concurrent`): the lines
//   of all of them go to the one that ends first.

import { format } from 'node:util';
import { vi } from 'vitest';

const WATCHED = ['warn', 'error'] as const;

type Watched = (typeof WATCHED)[number];
type Log = (...args: unknown[]) => void;

/** The part of a console that is watched; `console` fits. */
export type WatchedConsole = Record<Watched, Log>;

/** Where the warnings of the process come from; `process` fits. */
export interface WarningSource {
	on(event: 'warning', listener: (warning: Error) => void): unknown;
	off(event: 'warning', listener: (warning: Error) => void): unknown;
}

/** Fail when a test logged something: `logged` is what WarningWatch.stop() gave. */
export function assertQuiet(logged: readonly string[]): void {
	if (logged.length > 0) {
		throw new Error(
			`the test logged ${String(logged.length)} warning(s) or error(s); fix the cause, or expect it with a spy:\n` +
				logged.map((line) => `  - ${line}`).join('\n')
		);
	}
}

/** Remembers what one test logs: from start() until stop(). */
export class WarningWatch {
	readonly #target: WatchedConsole;
	readonly #source: WarningSource;
	readonly #originals = new Map<Watched, Log>();
	#started = false;
	#logged: string[] = [];

	constructor(target: WatchedConsole = console, source: WarningSource = process) {
		this.#target = target;
		this.#source = source;
	}

	/** Replace the watched methods with ones that remember, and listen to the process. */
	start(): void {
		if (this.#started) {
			return;
		}
		this.#started = true;
		this.#logged = [];
		for (const method of WATCHED) {
			const original = this.#target[method];
			// A mock from before the test belongs to the test file: it expects the call.
			if (!vi.isMockFunction(original)) {
				this.#originals.set(method, original);
				this.#target[method] = (...args) => {
					this.#logged.push(`console.${method}: ${format(...args)}`);
					original.apply(this.#target, args);
				};
			}
		}
		this.#source.on('warning', this.#onWarning);
	}

	/** Put everything back, and give the lines since start(). */
	stop(): string[] {
		if (!this.#started) {
			return [];
		}
		this.#started = false;
		for (const [method, original] of this.#originals) {
			// A spy the test left behind would put the remembering method back
			// when it is restored later: restore it now.
			const current = this.#target[method];
			if (vi.isMockFunction(current)) {
				current.mockRestore();
			}
			this.#target[method] = original;
		}
		this.#originals.clear();
		this.#source.off('warning', this.#onWarning);
		const logged = this.#logged;
		this.#logged = [];
		return logged;
	}

	readonly #onWarning = (warning: Error): void => {
		this.#logged.push(`process warning: ${warning.name}: ${warning.message}`);
	};
}
