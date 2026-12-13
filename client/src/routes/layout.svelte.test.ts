// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// @vitest-environment jsdom

import { render, screen } from '@testing-library/svelte';
import { createRawSnippet } from 'svelte';
import { describe, expect, it } from 'vitest';
import Layout from './+layout.svelte';

describe('the layout', { tags: ['medium'] }, () => {
	const children = createRawSnippet(() => ({ render: () => '<p>the page</p>' }));

	it('renders the page inside it', () => {
		render(Layout, { data: {}, params: {}, children });

		expect(screen.getByText('the page')).toBeDefined();
	});

	it('titles the document from the message catalogue', () => {
		render(Layout, { data: {}, params: {}, children });

		expect(document.title).toBe('Party notebook');
	});
});
