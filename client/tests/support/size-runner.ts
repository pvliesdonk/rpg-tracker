// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A Vitest runner that fails a test file when one of its tests does not
// carry exactly one size tag.
//
// Vitest refuses an unknown tag by itself (`strictTags`), but a test with no
// tag at all passes, and a `--tags-filter` then leaves it out of every
// selection. This runner looks at each file right after collection, so it
// also sees the tests a filter skipped, and no command-line flag turns it off.
//
// Vitest reports the failure as an unhandled error of the run, not as a
// failed file (#56).

import { TestRunner } from 'vitest';
import type { RunnerTestFile } from 'vitest';

export const SIZES: readonly string[] = ['small', 'medium', 'large'];

/** What the check reads of a collected test or suite; Vitest's tasks fit it. */
export interface CollectedTask {
	readonly name: string;
	readonly fullTestName?: string;
	readonly tags?: readonly string[];
	/** The tests and suites inside a suite; a test has none. */
	readonly tasks?: readonly CollectedTask[];
}

/** What the check reads of a collected test file. */
export interface CollectedFile {
	readonly name: string;
	readonly tasks: readonly CollectedTask[];
}

function* testsIn(tasks: readonly CollectedTask[]): Generator<CollectedTask> {
	for (const task of tasks) {
		if (task.tasks === undefined) {
			yield task;
		} else {
			yield* testsIn(task.tasks);
		}
	}
}

/** One line for each test in `file` that does not carry exactly one size tag. */
export function unsized(file: CollectedFile): string[] {
	const problems: string[] = [];
	for (const task of testsIn(file.tasks)) {
		const sizes = (task.tags ?? []).filter((tag) => SIZES.includes(tag));
		if (sizes.length !== 1) {
			const found = sizes.length === 0 ? 'no size tag' : `several size tags (${sizes.join(', ')})`;
			problems.push(`${file.name} > ${task.fullTestName ?? task.name}: ${found}`);
		}
	}
	return problems;
}

/** Fail when a test in `files` does not carry exactly one size tag. */
export function checkSizes(files: readonly CollectedFile[]): void {
	const problems = files.flatMap(unsized);
	if (problems.length > 0) {
		throw new Error(
			`every test must carry exactly one of the tags ${SIZES.join(', ')}:\n` +
				problems.map((problem) => `  - ${problem}`).join('\n')
		);
	}
}

export default class SizeRunner extends TestRunner {
	onCollected(files: RunnerTestFile[]): void {
		checkSizes(files);
	}
}
