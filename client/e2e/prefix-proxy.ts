// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// For the browser tests: mounts the page under /tracker the way an operator's
// proxy does (#262). It redirects /tracker to /tracker/, strips the prefix
// from everything under it and passes the request on to the server, and
// answers 404 to anything else, so a request that leaves the prefix fails.
//
// Usage: node e2e/prefix-proxy.ts <listen port> <server port>

import { createServer, request } from 'node:http';

const PREFIX = '/tracker';
const [listenPort, targetPort] = process.argv.slice(2).map(Number);

createServer((incoming, outgoing) => {
	const url = incoming.url ?? '/';
	if (url === PREFIX) {
		outgoing.writeHead(301, { location: `${PREFIX}/` }).end();
		return;
	}
	if (!url.startsWith(`${PREFIX}/`)) {
		outgoing.writeHead(404).end();
		return;
	}
	const forwarded = request(
		{
			host: '127.0.0.1',
			port: targetPort,
			method: incoming.method,
			path: url.slice(PREFIX.length),
			headers: incoming.headers
		},
		(answer) => {
			outgoing.writeHead(answer.statusCode ?? 502, answer.headers);
			answer.pipe(outgoing);
		}
	);
	forwarded.on('error', () => outgoing.writeHead(502).end());
	incoming.pipe(forwarded);
}).listen(listenPort, '127.0.0.1');
