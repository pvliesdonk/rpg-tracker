// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Renders the notebook's icon, static/favicon.svg, as the PNG files a phone
// installs it with: 192 and 512 px for the manifest (#296; design page,
// section 12). Run it after the drawing changes and commit what it writes; it
// draws with the Chromium the browser tests use, so `make install-browser`
// first.
//
// Usage: node scripts/render-icons.ts (it takes no arguments: it always reads
// static/favicon.svg and writes static/icon-<size>.png)

import { readFileSync } from 'node:fs';
import { chromium } from '@playwright/test';

/** The sizes the manifest names, in pixels: Chrome asks for 192 and 512. */
export const SIZES = [192, 512] as const;

/**
 * The page that shows the drawing filling a square of the given size.
 *
 * @param svg - The drawing's source.
 * @param size - The square's side in pixels.
 * @returns An HTML page with the drawing and nothing around it.
 */
export function iconPage(svg: string, size: number): string {
	const source = `data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}`;
	return `<!doctype html><style>html, body { margin: 0 }</style><img src="${source}" width="${String(size)}" height="${String(size)}" style="display: block">`;
}

/**
 * Writes each size of the icon beside the drawing.
 *
 * @returns Once every file is written.
 */
/* v8 ignore next 14 */
async function main(): Promise<void> {
	const svg = readFileSync('static/favicon.svg', 'utf8');
	const browser = await chromium.launch();
	try {
		for (const size of SIZES) {
			const page = await browser.newPage({ viewport: { width: size, height: size } });
			await page.setContent(iconPage(svg, size));
			await page.screenshot({ path: `static/icon-${String(size)}.png` });
			await page.close();
		}
	} finally {
		await browser.close();
	}
}

// Run by hand after the drawing changes; the tests import iconPage instead.
/* v8 ignore next 3 */
if (import.meta.main) {
	await main();
}
