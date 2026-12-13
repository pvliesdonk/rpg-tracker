// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// The party purse: what a list of changes adds up to.
//
// A change maps a denomination code ("gp", "sp") to a signed whole number:
// positive for coins that came in, negative for coins that went out.

/**
 * The total per denomination code of all `changes`.
 *
 * @throws RangeError for an amount that is not a whole number, and for a
 * total outside the range in which whole numbers are exact.
 */
export function purseTotals(
	changes: readonly Readonly<Record<string, number>>[]
): Record<string, number> {
	// A Map, so that a code such as "__proto__" is a key like any other.
	const totals = new Map<string, number>();
	for (const change of changes) {
		for (const [denomination, amount] of Object.entries(change)) {
			if (!Number.isSafeInteger(amount)) {
				throw new RangeError(
					`the amount of ${denomination} must be a whole number, not ${String(amount)}`
				);
			}
			const total = (totals.get(denomination) ?? 0) + amount;
			if (!Number.isSafeInteger(total)) {
				throw new RangeError(
					`the total of ${denomination} is outside the range of exact whole numbers`
				);
			}
			totals.set(denomination, total);
		}
	}
	return Object.fromEntries(totals);
}

const unusedOnPurpose = 1;
