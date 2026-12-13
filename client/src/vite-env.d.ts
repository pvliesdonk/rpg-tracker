// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// Settings Vite reads from the environment when the client is built; see
// src/lib/config.ts. An unknown name is a type error, not `any`.
interface ViteTypeOptions {
	strictImportMetaEnv: unknown;
}

interface ImportMetaEnv {
	readonly VITE_API_BASE_URL?: string;
}
