'use strict';

const SHELL_CACHE = 'xb-price-shell-v2';

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(SHELL_CACHE)
            .then(cache => cache.addAll(['./', './manifest.json', './icon.svg?v=2']))
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys()
            .then(keys => Promise.all(keys
                .filter(key => key.startsWith('xb-price-shell-') && key !== SHELL_CACHE)
                .map(key => caches.delete(key))))
            .then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', event => {
    const url = new URL(event.request.url);
    if (url.hostname === 'supabase.co' || url.hostname.endsWith('.supabase.co')) {
        event.respondWith(fetch(new Request(event.request, { cache: 'no-store' })));
        return;
    }

    if (url.origin !== self.location.origin || event.request.method !== 'GET') {
        return;
    }

    if (/(?:^|\/)(?:games|prices|history)\.json$/i.test(url.pathname)) {
        event.respondWith(fetch(new Request(event.request, { cache: 'no-store' })));
        return;
    }

    if (event.request.mode === 'navigate') {
        event.respondWith(
            fetch(event.request)
                .then(async response => {
                    if (response.ok) {
                        const cache = await caches.open(SHELL_CACHE);
                        await cache.put(event.request, response.clone());
                    }
                    return response;
                })
                .catch(async error => {
                    const cached = await caches.match(event.request);
                    if (cached) return cached;
                    throw error;
                })
        );
    }
});
