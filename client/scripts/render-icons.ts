// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Renders the notebook's icon, static/favicon.svg, as the PNG files a phone
// installs it with: 192 and 512 px for the manifest, and 180 px for an
// iPhone's home screen (#296; design page, section 12). Run it after the drawing changes and commit what it writes; it
// draws with the Chromium the browser tests use, so `make install-browser`
// first.
//
// Usage: node scripts/render-icons.ts (it takes no arguments: it always reads
// static/favicon.svg and writes the files of ICONS into static/)

import { readFileSync } from 'node:fs';
import { chromium } from '@playwright/test';

/**
 * Each file written, with its side in pixels: Chrome asks the manifest for 192
 * and 512, Apple names 180 for an iPhone's touch icon
 * (docs/design/reference/web-app-install.md).
 */
export const ICONS = {
	'icon-192.png': 192,
	'icon-512.png': 512,
	'apple-touch-icon.png': 180
} as const;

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
		for (const [name, size] of Object.entries(ICONS)) {
			const page = await browser.newPage({ viewport: { width: size, height: size } });
			await page.setContent(iconPage(svg, size));
			await page.screenshot({ path: `static/${name}` });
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
