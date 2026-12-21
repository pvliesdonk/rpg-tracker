// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Calendar dates as the screens show them. A session's date is a calendar
// date, YYYY-MM-DD, with no time and no time zone (types.ts, SessionView), so
// it is read as that day on the phone, never through `new Date(date)`, which
// reads it as midnight UTC and shows the day before west of Greenwich.

/**
 * A calendar date in the phone's own format: its weekday, day and month.
 *
 * Args:
 *     date: The date as YYYY-MM-DD, as the server gives it; a date in another
 *         form is not checked, and shows as some other day.
 *     locale: The locale to format it in; the phone's own when absent.
 *
 * Returns:
 *     The date as the phone writes it, such as "Saturday 5 December".
 */
export function shownDate(date: string, locale?: string): string {
	const [year = 0, month = 1, day = 1] = date.split('-').map(Number);
	return new Intl.DateTimeFormat(locale, {
		weekday: 'long',
		day: 'numeric',
		month: 'long'
	}).format(new Date(year, month - 1, day));
}

/**
 * The phone's calendar date at a moment, as YYYY-MM-DD.
 *
 * Args:
 *     now: The moment, read in the phone's time zone.
 *
 * Returns:
 *     That day's date as YYYY-MM-DD.
 */
export function dateOn(now: Date): string {
	const pad = (value: number) => String(value).padStart(2, '0');
	return `${String(now.getFullYear())}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}
