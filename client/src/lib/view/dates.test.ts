// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

import { describe, expect, it, onTestFinished, vi } from 'vitest';
import { dateOn, shownDate } from './dates.ts';

describe('dates as the screens show them', { tags: ['small'] }, () => {
	it('writes a calendar date with its weekday, day and month, in the locale given', () => {
		expect(shownDate('2026-12-05', 'en-GB')).toBe('Saturday 5 December');
		expect(shownDate('2026-12-05', 'nl-NL')).toBe('zaterdag 5 december');
	});

	it('reads a date as that day on the phone, not as midnight UTC', () => {
		// A phone west of Greenwich, where midnight UTC on 1 January is still 31 December.
		vi.stubEnv('TZ', 'America/New_York');
		onTestFinished(() => {
			vi.unstubAllEnvs();
		});
		expect(shownDate('2027-01-01', 'en-GB')).toBe('Friday 1 January');
	});

	it("gives the phone's date at a moment, in its own time zone", () => {
		expect(dateOn(new Date(2026, 11, 5, 23, 30))).toBe('2026-12-05');
		expect(dateOn(new Date(2027, 0, 9, 0, 15))).toBe('2027-01-09');
	});
});
