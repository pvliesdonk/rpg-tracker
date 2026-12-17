// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The other half of the domain boundary: tsconfig.domain.json type-checks
// the domain module against the language alone, so a browser or Node global
// does not compile there (`make boundary-client`). Each test compiles a short
// source at a path under src/lib/domain/ with that configuration's options,
// in this process, and looks at the errors it gives (#74).

import { fileURLToPath } from 'node:url';
import ts from 'typescript';
import { describe, expect, it } from 'vitest';

const CLIENT = fileURLToPath(new URL('../../', import.meta.url));

/** tsconfig.domain.json as tsc reads it, with `extends` resolved. */
function domainConfig(): ts.ParsedCommandLine {
	const parsed = ts.getParsedCommandLineOfConfigFile(`${CLIENT}tsconfig.domain.json`, undefined, {
		...ts.sys,
		onUnRecoverableConfigFileDiagnostic: (diagnostic) => {
			throw new Error(ts.flattenDiagnosticMessageText(diagnostic.messageText, '\n'));
		}
	});
	if (parsed === undefined) throw new Error('tsconfig.domain.json could not be read');
	return parsed;
}

const config = domainConfig();

/** The type errors of `code` saved at `file` (relative to client/), as text. */
function typeErrors(file: string, code: string): string[] {
	const probe = `${CLIENT}${file}`;
	const host = ts.createCompilerHost(config.options);
	const real = {
		fileExists: host.fileExists.bind(host),
		getSourceFile: host.getSourceFile.bind(host)
	};
	host.fileExists = (name) => name === probe || real.fileExists(name);
	host.getSourceFile = (name, version, ...rest) =>
		name === probe
			? ts.createSourceFile(name, code, version)
			: real.getSourceFile(name, version, ...rest);
	const program = ts.createProgram({ rootNames: [probe], options: config.options, host });
	return ts
		.getPreEmitDiagnostics(program, program.getSourceFile(probe))
		.map(({ messageText }) => ts.flattenDiagnosticMessageText(messageText, '\n'));
}

describe('the domain type check', { tags: ['medium'] }, () => {
	it('covers the domain modules and their tests', () => {
		expect(config.fileNames).toEqual(
			expect.arrayContaining([
				`${CLIENT}src/lib/domain/purse.ts`,
				`${CLIENT}src/lib/domain/purse.test.ts`
			])
		);
	});

	it.each([
		[
			'a browser global in a module',
			'src/lib/domain/probe.ts',
			'window',
			'export const w = window.innerWidth;'
		],
		[
			'a Node global in a module',
			'src/lib/domain/probe.ts',
			'process',
			'export const e = process.env;'
		],
		[
			'a browser global in a test',
			'src/lib/domain/probe.test.ts',
			'document',
			"import { expect } from 'vitest';\nexpect(document.title).toBe('');"
		],
		[
			'a Node global in a test',
			'src/lib/domain/probe.test.ts',
			'process',
			"import { expect } from 'vitest';\nexpect(process.env).toBeDefined();"
		]
	])('refuses %s', (_, file, name, code) => {
		expect(typeErrors(file, code)).toEqual([expect.stringContaining(`Cannot find name '${name}'`)]);
	});

	it.each([
		[
			'the language in a module',
			'src/lib/domain/probe.ts',
			'export const n: number = Math.max(1, 2);'
		],
		[
			'the test framework in a test',
			'src/lib/domain/probe.test.ts',
			"import { expect } from 'vitest';\nexpect(Math.max(1, 2)).toBe(2);"
		]
	])('accepts %s', (_, file, code) => {
		expect(typeErrors(file, code)).toEqual([]);
	});
});
