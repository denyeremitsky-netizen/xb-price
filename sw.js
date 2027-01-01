'use strict';

self.addEventListener('install', event => {
    event.waitUntil(self.skipWaiting());
});

self.addEventListener('activate', event => {
    event.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', event => {
    const url = new URL(event.request.url);
    if (url.origin !== self.location.origin || !/(?:^|\/)(?:games|prices|history)\.json$/i.test(url.pathname)) {
        return;
    }

    event.respondWith(fetch(new Request(event.request, { cache: 'no-store' })));
});
