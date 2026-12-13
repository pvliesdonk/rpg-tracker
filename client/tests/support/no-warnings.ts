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
// `beforeAll`) is left alone. A spy that the test leaves on a watched method
// is overwritten when the test ends; when Vitest restores that spy later
// (`vi.restoreAllMocks()`), the remembering method comes back; what it is
// given before the next test starts is passed on and not counted.
//
// It does not see (#54):
//
// - a warning logged outside a single test: module top level and `beforeAll`;
// - a warning of the process that arrives later than the tick after the
//   test: it counts for the test that runs then, or for none;
// - a warning from a method that is a mock before the test starts, also when
//   that mock only listens;
// - output that does not pass through `console.warn` or `console.error`;
// - tests that run concurrently in one file (`test.concurrent`): the lines
//   of all of them go to the one that ends first.
//
// A `test.fails` takes the failure of this check for the one it expects (#55).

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
	/** The method that remembers, one for each watched method, the same for every test. */
	readonly #remembering: Record<Watched, Log>;
	/** What each remembering method passes the call on to: the method it replaced last. */
	readonly #replaced = new Map<Watched, Log>();
	/** The methods that are watched in the test that runs now. */
	readonly #watching = new Set<Watched>();
	#started = false;
	#logged: string[] = [];

	constructor(target: WatchedConsole = console, source: WarningSource = process) {
		this.#target = target;
		this.#source = source;
		this.#remembering = { warn: this.#remember('warn'), error: this.#remember('error') };
	}

	/** Replace the watched methods with ones that remember, and listen to the process. */
	start(): void {
		if (this.#started) {
			return;
		}
		this.#started = true;
		// A new list: what a remembering method was given between two tests is dropped.
		this.#logged = [];
		for (const method of WATCHED) {
			const current = this.#target[method];
			// A mock from before the test belongs to the test file: it expects the call.
			if (!vi.isMockFunction(current)) {
				// The remembering method can be in place already: a spy that an
				// earlier test left on it was restored after that test.
				if (current !== this.#remembering[method]) {
					this.#replaced.set(method, current);
					this.#target[method] = this.#remembering[method];
				}
				this.#watching.add(method);
			}
		}
		this.#source.on('warning', this.#onWarning);
	}

	/** Put the watched methods back, and give the lines since start(). */
	stop(): string[] {
		for (const method of this.#watching) {
			const replaced = this.#replaced.get(method);
			if (replaced !== undefined) {
				this.#target[method] = replaced;
			}
		}
		this.#watching.clear();
		this.#started = false;
		this.#source.off('warning', this.#onWarning);
		return this.#logged;
	}

	/** The method that stands in for `method`: it remembers, and passes the call on. */
	#remember(method: Watched): Log {
		return (...args) => {
			this.#logged.push(`console.${method}: ${format(...args)}`);
			this.#replaced.get(method)?.apply(this.#target, args);
		};
	}

	readonly #onWarning = (warning: Error): void => {
		this.#logged.push(`process warning: ${warning.name}: ${warning.message}`);
	};
}
