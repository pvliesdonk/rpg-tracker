// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Removes the container WebKit's server runs in (WEBKIT_IN_DOCKER=1,
// playwright.config.ts) when the run ends. Playwright runs this before it
// stops its web servers. Stopping `docker run` alone left the container
// running after a whole run, and holding its port, which fails the next run
// (docs/design/reference/quality-floor-checks.md, Running WebKit).

import { execFileSync } from 'node:child_process';

/**
 * The name the run's WebKit container is given.
 *
 * @param serverPath - The path made for the run, which its server answers under.
 * @returns A name no other run's container has.
 */
export function webkitContainer(serverPath: string): string {
	return `whatshisname-webkit-${serverPath}`;
}

/**
 * Removes the run's WebKit container, running or not.
 *
 * @returns Once docker has removed it.
 */
export default function removeWebkitContainer(): void {
	const serverPath = process.env['WEBKIT_SERVER_PATH'];
	if (serverPath === undefined) return;
	execFileSync('docker', ['rm', '--force', webkitContainer(serverPath)], { stdio: 'ignore' });
}
