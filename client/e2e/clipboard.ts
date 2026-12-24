// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import type { Page } from '@playwright/test';

/**
 * Lets the page copy text when the user asks, as a phone's browser does.
 * Headless Chromium refuses until the test grants it; WebKit has no such
 * permission to grant, and copies (docs/design/reference/copying-text.md).
 */
export async function allowCopying(page: Page): Promise<void> {
	const context = page.context();
	if (context.browser()?.browserType().name() === 'chromium')
		await context.grantPermissions(['clipboard-write']);
}
