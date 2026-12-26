// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A browser's storage that refuses, and what another tab tells this one of it
// (docs/design/reference/kept-text.md, How a refusal shows; Two tabs). For one that
// keeps what it is given, a small test takes Node's own sessionStorage.

/** Refuses as a browser does that is set to keep nothing: reading the property throws. */
export function refused(): never {
	throw new DOMException('refused', 'SecurityError');
}

/** A storage without room: it gives and removes what it has, and takes nothing. */
export function full(storage: Storage): Storage {
	return {
		get length() {
			return storage.length;
		},
		key: (at) => storage.key(at),
		getItem: (key) => storage.getItem(key),
		removeItem: (key) => {
			storage.removeItem(key);
		},
		clear: () => {
			storage.clear();
		},
		setItem: () => {
			throw new DOMException('no room', 'QuotaExceededError');
		}
	};
}

/** A window that other tabs write beside: whether someone types in it, and what it is told. */
export class FakeWindow extends EventTarget {
	focused = false;
	readonly document = { hasFocus: () => this.focused };

	/** Tells the window that another tab wrote `newValue` under a key, removed it (null), or, without a key, cleared everything. */
	tell(key: string | null, newValue: string | null): void {
		this.dispatchEvent(Object.assign(new Event('storage'), { key, newValue }));
	}
}
