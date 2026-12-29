<!DOCTYPE html>
<html lang="ru" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>XB Price</title>
    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23107C41'/%3E%3Cpath fill='%23fff' d='M16 5a11 11 0 1 0 0 22 11 11 0 0 0 0-22zm-4.5 3.6c1.5-.3 3.2.4 4.5 1.7 1.3-1.3 3-2 4.5-1.7-1.1.8-2.3 2-3.4 3.4 2.4 2.2 4.2 4.9 4.7 6.8a9 9 0 0 1-11.6 0c.5-1.9 2.3-4.6 4.7-6.8-1.1-1.4-2.3-2.6-3.4-3.4z'/%3E%3C/svg%3E">
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    colors: {
                        bg: '#0E0E0E',
                        card: '#161616',
                        elevated: '#222222',
                        border: '#2A2A2A',
                        xbox: {
                            DEFAULT: '#107C41',
                            light: '#16A34A',
                            dark: '#0B5A2E'
                        },
                        atl: '#F59E0B'
                    },
                    fontFamily: {
                        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif']
                    }
                }
            }
        };
    </script>
    <!-- Google Fonts: Inter -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <!-- Chart.js CDN -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {
            background-color: #0E0E0E;
            color: #F3F4F6;
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            -webkit-tap-highlight-color: transparent;
        }
        ::-webkit-scrollbar { width: 7px; height: 7px; }
        ::-webkit-scrollbar-track { background: #0E0E0E; }
        ::-webkit-scrollbar-thumb { background: #2E2E2E; border-radius: 9999px; }
        ::-webkit-scrollbar-thumb:hover { background: #107C41; }
        .no-scrollbar::-webkit-scrollbar { display: none; }
        .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
        .line-clamp-2 {
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }
    </style>
</head>
<body class="min-h-screen flex flex-col overflow-x-hidden">

    <!-- Header -->
    <header class="sticky top-0 z-40 bg-[#0E0E0E]/95 backdrop-blur-md border-b border-border">
        <div class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 py-3">
            <div class="flex items-center justify-between gap-2 sm:gap-3">
                <!-- Logo -->
                <div class="flex items-center gap-2 shrink-0 cursor-pointer" id="logoHomeBtn">
                    <div class="w-8 h-8 sm:w-9 sm:h-9 rounded-xl bg-xbox flex items-center justify-center shadow-lg shadow-xbox/25">
                        <svg class="w-4 h-4 sm:w-5 sm:h-5 text-white" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                            <path d="M12 2C6.48 2 2 6.48 2 12c0 2.17.7 4.18 1.88 5.82.38-.52.86-1.1 1.43-1.71 1.69-1.8 4.02-3.54 6.69-4.9 2.67 1.36 5 3.1 6.69 4.9.57.61 1.05 1.19 1.43 1.71A9.95 9.95 0 0 0 22 12c0-5.52-4.48-10-10-10zm-5.22 3.35c.85-.46 1.81-.79 2.83-.97.5.39 1.19.99 2.39 2.09 1.2-1.1 1.89-1.7 2.39-2.09 1.02.18 1.98.51 2.83.97-.97.81-2.32 2.04-3.77 3.63-1.45-1.59-2.8-2.82-3.77-3.63zM12 13.78c-2.22 1.23-4.23 2.79-5.73 4.39-.34.36-.63.7-.88 1.02A9.93 9.93 0 0 0 12 22a9.93 9.93 0 0 0 6.61-2.81c-.25-.32-.54-.66-.88-1.02-1.5-1.6-3.51-3.16-5.73-4.39z"/>
                        </svg>
                    </div>
                    <div class="leading-tight">
                        <span class="block text-sm sm:text-lg font-extrabold tracking-tight text-white">XB <span class="text-xbox-light">Price</span></span>
                        <span id="liveStatusText" class="block text-[10px] text-gray-500 font-medium truncate max-w-[170px] sm:max-w-none"></span>
                    </div>
                </div>

                <!-- Search (Desktop) -->
                <div class="hidden md:block flex-1 max-w-md mx-2 relative">
                    <svg class="w-4 h-4 text-gray-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
                    </svg>
                    <input
                        id="searchInputDesktop"
                        type="text"
                        class="search-input w-full pl-10 pr-4 py-2 rounded-xl bg-card border border-border text-sm text-white placeholder-gray-500 focus:outline-none focus:border-xbox-light transition"
                        placeholder="Поиск игр или BigId..."
                    >
                </div>

                <!-- Right Controls: Profile Menu Button -->
                <div class="relative flex items-center gap-2 shrink-0" id="profileMenuWrapper">
                    <button
                        id="profileMenuBtn"
                        type="button"
                        aria-haspopup="true"
                        aria-expanded="false"
                        aria-label="Profile and settings"
                        class="flex items-center gap-2 px-2.5 sm:px-3 py-1.5 sm:py-2 rounded-xl bg-card hover:bg-elevated border border-border text-xs sm:text-sm font-semibold text-white transition cursor-pointer shrink-0"
                    >
                        <span class="w-6 h-6 rounded-full bg-xbox/20 text-xbox-light flex items-center justify-center">
                            <svg class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>
                            </svg>
                        </span>
                        <span id="profileBtnLabel" class="hidden sm:inline">Профиль</span>
                    </button>

                    <!-- Profile Dropdown Panel -->
                    <div
                        id="profileDropdown"
                        class="hidden absolute right-0 top-full mt-2 w-64 sm:w-72 p-3.5 rounded-2xl bg-[#161616] border border-border shadow-2xl z-50 space-y-3.5"
                    >
                        <div>
                            <label for="regionSelect" id="profileRegionLabel" class="block text-[11px] font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Регион</label>
                            <select
                                id="regionSelect"
                                aria-label="Store region"
                                class="w-full px-3 py-2 rounded-xl bg-elevated border border-border text-xs sm:text-sm font-medium text-white focus:outline-none focus:border-xbox-light cursor-pointer transition"
                            ></select>
                        </div>

                        <div>
                            <label for="displayCurrencySelect" id="profileCurrencyLabel" class="block text-[11px] font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Валюта</label>
                            <select
                                id="displayCurrencySelect"
                                aria-label="Display currency"
                                class="w-full px-3 py-2 rounded-xl bg-elevated border border-border text-xs sm:text-sm font-semibold text-xbox-light focus:outline-none focus:border-xbox-light cursor-pointer transition"
                            ></select>
                        </div>

                        <div>
                            <span id="profileLangLabel" class="block text-[11px] font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Язык</span>
                            <button
                                id="langToggleBtn"
                                type="button"
                                class="w-full flex items-center justify-between px-3 py-2 rounded-xl bg-elevated hover:bg-border border border-border text-xs sm:text-sm font-bold text-white transition cursor-pointer"
                            >
                                <span class="flex items-center gap-2">
                                    <svg class="w-4 h-4 text-xbox-light shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                        <circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
                                    </svg>
                                    <span id="langCode">RU</span>
                                </span>
                                <span class="text-[11px] font-medium text-gray-400">RU / UA / EN</span>
                            </button>
                        </div>

                        <div class="pt-2 border-t border-border">
                            <button
                                id="profileWishlistBtn"
                                type="button"
                                class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl bg-xbox/15 hover:bg-xbox/25 border border-xbox/40 text-xs sm:text-sm font-semibold text-white transition cursor-pointer"
                            >
                                <span class="flex items-center gap-2">
                                    <svg class="w-4 h-4 text-red-400 fill-red-400 shrink-0" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="2">
                                        <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>
                                    </svg>
                                    <span id="profileWishlistLabel">Избранное</span>
                                </span>
                                <span id="profileWishlistCount" class="px-2 py-0.5 rounded-md bg-black/35 text-xs font-bold text-xbox-light">0</span>
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Search (Mobile) -->
            <div class="md:hidden mt-2.5 relative">
                <svg class="w-4 h-4 text-gray-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
                </svg>
                <input
                    id="searchInputMobile"
                    type="text"
                    class="search-input w-full pl-10 pr-4 py-2 rounded-xl bg-card border border-border text-sm text-white placeholder-gray-500 focus:outline-none focus:border-xbox-light transition"
                    placeholder="Поиск игр или BigId..."
                >
            </div>

            <!-- Navigation Tabs -->
            <nav class="mt-3 flex items-center gap-1.5 sm:gap-2 overflow-x-auto no-scrollbar pb-0.5" aria-label="Primary navigation">
                <button type="button" data-tab="all" class="nav-tab px-3 sm:px-3.5 py-1.5 rounded-xl text-xs sm:text-sm font-semibold whitespace-nowrap transition cursor-pointer"></button>
                <button type="button" data-tab="deals" class="nav-tab px-3 sm:px-3.5 py-1.5 rounded-xl text-xs sm:text-sm font-semibold whitespace-nowrap transition cursor-pointer"></button>
                <button type="button" data-tab="gamepass" class="nav-tab px-3 sm:px-3.5 py-1.5 rounded-xl text-xs sm:text-sm font-semibold whitespace-nowrap transition cursor-pointer"></button>
            </nav>
        </div>
    </header>

    <!-- Main Content -->
    <main class="flex-1 max-w-7xl w-full mx-auto px-3 sm:px-6 lg:px-8 py-4 sm:py-6 space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div id="budgetChips" class="flex items-center gap-1.5 sm:gap-2 overflow-x-auto no-scrollbar pb-0.5"></div>
            <div class="flex items-center justify-between sm:justify-end gap-3 shrink-0">
                <span id="resultCounter" class="text-xs sm:text-sm font-medium text-gray-400"></span>
                <select
                    id="sortSelect"
                    aria-label="Sort games"
                    class="px-3 py-1.5 rounded-xl bg-card hover:bg-elevated border border-border text-xs sm:text-sm font-medium text-white focus:outline-none focus:border-xbox-light cursor-pointer transition"
                ></select>
            </div>
        </div>

        <!-- Games Grid -->
        <div id="gamesGrid" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-3 sm:gap-4"></div>

        <!-- Empty State -->
        <div id="emptyState" class="hidden flex-col items-center justify-center text-center py-16 px-4 rounded-2xl bg-card border border-border">
            <svg class="w-12 h-12 text-gray-600 mb-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
            </svg>
            <h2 id="emptyTitle" class="text-lg font-bold text-white mb-1"></h2>
            <p id="emptyDesc" class="text-sm text-gray-400 max-w-sm"></p>
        </div>
    </main>

    <!-- Footer -->
    <footer class="border-t border-border py-5 px-4 text-center">
        <p id="footerText" class="text-xs text-gray-500 max-w-3xl mx-auto"></p>
    </footer>

    <!-- Game Details Modal -->
    <div id="gameModal" class="hidden fixed inset-0 z-50 bg-black/80 backdrop-blur-sm items-center justify-center p-3 sm:p-6 overflow-y-auto">
        <div class="relative w-full max-w-3xl my-auto rounded-2xl bg-[#161616] border border-border shadow-2xl overflow-hidden">
            <div id="modalBanner" class="relative p-5 sm:p-6 min-h-[190px] flex flex-col justify-end overflow-hidden rounded-t-2xl bg-gradient-to-br from-emerald-900 to-black">
                <img id="modalBannerImg" src="" alt="" class="hidden absolute inset-0 w-full h-full object-cover opacity-55">
                <div class="absolute inset-0 bg-gradient-to-t from-[#161616] via-[#161616]/55 to-transparent pointer-events-none"></div>

                <button
                    id="closeModalBtn"
                    type="button"
                    aria-label="Close modal"
                    class="absolute top-3 right-3 z-20 w-9 h-9 rounded-full bg-black/60 hover:bg-black/90 text-white flex items-center justify-center border border-white/15 transition cursor-pointer"
                >
                    <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M18 6 6 18"/><path d="m6 6 12 12"/>
                    </svg>
                </button>

                <div class="relative z-10 space-y-2.5">
                    <div id="modalBadges" class="flex flex-wrap gap-1.5"></div>
                    <h2 id="modalTitle" class="text-xl sm:text-2xl font-extrabold text-white leading-tight"></h2>
                    <div class="flex flex-wrap items-center justify-between gap-2 pt-1">
                        <button id="modalFavBtn" type="button"></button>
                    </div>
                </div>
            </div>

            <div class="p-4 sm:p-6 space-y-5">
                <!-- Current Region Price Summary -->
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 p-4 rounded-2xl bg-elevated/60 border border-border">
                    <div>
                        <p id="modalPriceRegionLabel" class="text-xs text-gray-400 mb-1"></p>
                        <div class="flex items-baseline gap-2.5 flex-wrap">
                            <span id="modalCurrentPrice" class="text-2xl sm:text-3xl font-extrabold text-white"></span>
                            <span id="modalOldPrice" class="text-sm text-gray-500 line-through hidden"></span>
                            <span id="modalDiscountPill" class="hidden px-2 py-0.5 rounded-lg bg-xbox-light text-white text-xs font-bold"></span>
                        </div>
                        <p id="modalLocalPriceHint" class="hidden text-xs text-gray-400 mt-1"></p>
                    </div>
                    <div class="sm:text-right flex flex-col sm:items-end justify-center">
                        <p id="modalBestRegionLabel" class="text-xs text-gray-400 mb-1"></p>
                        <span id="modalBestRegionPrice" class="text-lg sm:text-xl font-bold text-xbox-light"></span>
                    </div>
                </div>

                <!-- 5-Region Price Comparison Table -->
                <div>
                    <h3 id="modalCompareTitle" class="text-sm sm:text-base font-bold text-white mb-2.5"></h3>
                    <div class="overflow-x-auto rounded-2xl border border-border bg-[#121212]">
                        <table class="w-full text-left text-xs sm:text-sm">
                            <thead>
                                <tr class="border-b border-border text-[11px] uppercase tracking-wider text-gray-400">
                                    <th id="thRegion" class="py-2.5 px-3 sm:px-4">Регион</th>
                                    <th id="thDiscount" class="py-2.5 px-2 text-center">%</th>
                                    <th id="thLocal" class="py-2.5 px-3 sm:px-4 text-right">Местная</th>
                                    <th id="thConverted" class="py-2.5 px-3 sm:px-4 text-right">В базовой</th>
                                </tr>
                            </thead>
                            <tbody id="compareTableBody" class="divide-y divide-border/60"></tbody>
                        </table>
                    </div>
                </div>

                <!-- 12-Month Price History Chart (Chart.js) -->
                <div class="p-4 rounded-2xl bg-[#121212] border border-border">
                    <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
                        <div class="flex items-baseline gap-2 flex-wrap">
                            <h3 id="modalChartTitle" class="text-sm sm:text-base font-bold text-white"></h3>
                            <span id="modalChartNote" class="text-[11px] text-gray-500"></span>
                        </div>
                        <div class="flex items-center gap-3 text-[11px] sm:text-xs">
                            <span id="statLow" class="text-atl font-semibold"></span>
                            <span id="statHigh" class="text-gray-400 font-medium"></span>
                        </div>
                    </div>
                    <div class="relative w-full h-52 sm:h-60">
                        <canvas id="priceHistoryChart"></canvas>
                    </div>
                </div>

                <!-- Target Price Alert Form -->
                <div class="p-4 rounded-2xl bg-[#121212] border border-border">
                    <label for="targetPriceInput" class="flex items-center gap-2 text-xs sm:text-sm font-semibold text-gray-200 mb-2.5">
                        <svg class="w-4 h-4 text-xbox-light shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>
                        </svg>
                        <span id="alertFormLabel"></span>
                    </label>
                    <form id="alertForm" class="flex flex-wrap sm:flex-nowrap items-center gap-2">
                        <input
                            id="targetPriceInput"
                            type="number"
                            step="0.01"
                            min="0"
                            class="min-w-0 flex-1 w-full sm:w-auto px-3.5 py-2.5 rounded-xl bg-elevated border border-border text-sm text-white placeholder-gray-500 focus:outline-none focus:border-xbox-light"
                            placeholder="0.00"
                        >
                        <button
                            id="saveAlertBtn"
                            type="submit"
                            class="shrink-0 w-full sm:w-auto px-5 py-2.5 rounded-xl bg-xbox hover:bg-xbox-light text-white text-sm font-semibold transition cursor-pointer"
                        >Сохранить</button>
                    </form>
                    <div id="activeAlertRow" class="hidden mt-2.5 flex items-center justify-between gap-2 text-xs text-xbox-light">
                        <span id="activeAlertText"></span>
                        <button id="removeAlertBtn" type="button" class="text-red-400 hover:text-red-300 underline cursor-pointer shrink-0"></button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Toast Container -->
    <div id="toastContainer" class="fixed bottom-4 right-4 left-4 sm:left-auto z-[60] flex flex-col gap-2 pointer-events-none"></div>

    <script>
        document.addEventListener('DOMContentLoaded', () => {
            'use strict';

            const REGIONS = [
                { code: 'PL', flag: '🇵🇱', currency: 'PLN', symbol: 'zł', rateFromUSD: 4.00, names: { ru: 'Польша', ua: 'Польща', en: 'Poland' } },
                { code: 'TR', flag: '🇹🇷', currency: 'TRY', symbol: '₺', rateFromUSD: 34.50, names: { ru: 'Турция', ua: 'Туреччина', en: 'Turkey' } },
                { code: 'UA', flag: '🇺🇦', currency: 'UAH', symbol: '₴', rateFromUSD: 41.50, names: { ru: 'Украина', ua: 'Україна', en: 'Ukraine' } },
                { code: 'KR', flag: '🇰🇷', currency: 'KRW', symbol: '₩', rateFromUSD: 1385.00, names: { ru: 'Южная Корея', ua: 'Південна Корея', en: 'South Korea' } },
                { code: 'JP', flag: '🇯🇵', currency: 'JPY', symbol: '¥', rateFromUSD: 152.00, names: { ru: 'Япония', ua: 'Японія', en: 'Japan' } }
            ];

            const EXTRA_CURRENCIES = [
                { code: 'USD', currency: 'USD', symbol: '$', rateFromUSD: 1.00 },
                { code: 'EUR', currency: 'EUR', symbol: '€', rateFromUSD: 0.9364 }
            ];

            const KEYS = {
                region: 'xpt_v2_region',
                displayCurrency: 'xpt_v2_display_currency',
                lang: 'xpt_v2_lang',
                wishlist: 'xpt_v2_wishlist',
                alerts: 'xpt_v2_alerts'
            };

            const I18N = {
                ru: {
                    profile: 'Профиль',
                    regionLabel: 'Регион',
                    currencyLabel: 'Валюта',
                    langLabel: 'Язык',
                    search: 'Поиск игр или BigId...',
                    tabAll: 'Все игры',
                    tabDeals: 'Скидки',
                    tabGamePass: 'Game Pass',
                    tabWishlist: 'Избранное',
                    budgetAll: 'Любой бюджет',
                    budgetUnder: 'До',
                    sortDiscount: 'По скидке',
                    sortPriceAsc: 'Сначала дешёвые',
                    sortPriceDesc: 'Сначала дорогие',
                    sortAlpha: 'По алфавиту (A-Z)',
                    resultsCount: (n) => `Найдено: ${n}`,
                    emptyTitle: 'Ничего не найдено',
                    emptyDesc: 'Попробуйте изменить фильтры, бюджет или поисковый запрос.',
                    loadErrorTitle: 'Не удалось загрузить каталог',
                    loadErrorDesc: 'Проверьте, что файл prices.json опубликован в репозитории и обновите страницу.',
                    footerLoading: 'XB Price — загрузка актуальных цен Microsoft Store…',
                    footerError: 'XB Price — ошибка загрузки prices.json.',
                    footerLive: (liveCount, updatedStr) => `XB Price — живые цены Microsoft Store для ${liveCount} игр (обновлено: ${updatedStr}, курсы из prices.json). Прямых цен Xbox Store для UA нет, поэтому UAH считается по курсу.`,
                    addFav: 'В избранное',
                    inFav: 'В избранном',
                    priceIn: 'Цена в регионе',
                    bestPriceLabel: 'Лучшая цена среди доступных регионов',
                    bestBadge: 'Лучшая цена',
                    compareTitle: 'Сравнение цен в 5 регионах',
                    thRegion: 'Регион',
                    thDiscount: 'Скидка',
                    thLocal: 'Местная цена',
                    thConverted: 'В валюте',
                    chartTitle: 'История цен (12 мес.)',
                    chartEstNote: '(примерный график)',
                    lowLabel: 'Мин:',
                    highLabel: 'Макс:',
                    alertLabel: 'Уведомить при цене ниже',
                    alertPlaceholder: 'Например:',
                    save: 'Сохранить',
                    remove: 'Удалить',
                    alertActive: 'Активно: уведомим ниже',
                    alertSaved: 'Уведомление сохранено',
                    alertRemoved: 'Уведомление удалено',
                    localPricePrefix: 'Местная цена:',
                    noPriceInRegion: 'Нет прямой цены в',
                    noDirectStore: 'Нет в сторе',
                    bestShort: 'Лучшая:',
                    noPriceModalDesc: 'Прямой покупки Xbox Store в этом регионе нет. Ориентируйтесь на лучшую цену справа или выберите PL, TR, KR или JP.',
                    loadingStatus: 'Загрузка prices.json…',
                    offlineStatus: 'Ошибка загрузки',
                    liveStatus: (n, dt) => `${n} LIVE · ${dt}`,
                    months: ['Янв', 'Фев', 'Мар', 'Апр', 'Май', 'Июн', 'Июл', 'Авг', 'Сен', 'Окт', 'Ноя', 'Дек']
                },
                ua: {
                    profile: 'Профіль',
                    regionLabel: 'Регіон',
                    currencyLabel: 'Валюта',
                    langLabel: 'Мова',
                    search: 'Пошук ігор або BigId...',
                    tabAll: 'Усі ігри',
                    tabDeals: 'Знижки',
                    tabGamePass: 'Game Pass',
                    tabWishlist: 'Обране',
                    budgetAll: 'Будь-який бюджет',
                    budgetUnder: 'До',
                    sortDiscount: 'За знижкою',
                    sortPriceAsc: 'Спочатку дешеві',
                    sortPriceDesc: 'Спочатку дорогі',
                    sortAlpha: 'За алфавітом (A-Z)',
                    resultsCount: (n) => `Знайдено: ${n}`,
                    emptyTitle: 'Нічого не знайдено',
                    emptyDesc: 'Спробуйте змінити фільтри, бюджет або пошуковий запит.',
                    loadErrorTitle: 'Не вдалося завантажити каталог',
                    loadErrorDesc: 'Перевірте, що файл prices.json опубліковано в репозиторії, і оновіть сторінку.',
                    footerLoading: 'XB Price — завантаження актуальних цін Microsoft Store…',
                    footerError: 'XB Price — помилка завантаження prices.json.',
                    footerLive: (liveCount, updatedStr) => `XB Price — живі ціни Microsoft Store для ${liveCount} ігор (оновлено: ${updatedStr}, курси з prices.json). Прямих цін Xbox Store для UA немає, тому UAH рахується за курсом.`,
                    addFav: 'В обране',
                    inFav: 'В обраному',
                    priceIn: 'Ціна в регіоні',
                    bestPriceLabel: 'Найкраща ціна серед доступних регіонів',
                    bestBadge: 'Найкраща ціна',
                    compareTitle: 'Порівняння цін у 5 регіонах',
                    thRegion: 'Регіон',
                    thDiscount: 'Знижка',
                    thLocal: 'Місцева ціна',
                    thConverted: 'У валюті',
                    chartTitle: 'Історія цін (12 міс.)',
                    chartEstNote: '(орієнтовний графік)',
                    lowLabel: 'Мін:',
                    highLabel: 'Макс:',
                    alertLabel: 'Сповістити при ціні нижче',
                    alertPlaceholder: 'Наприклад:',
                    save: 'Зберегти',
                    remove: 'Видалити',
                    alertActive: 'Активно: сповістимо нижче',
                    alertSaved: 'Сповіщення збережено',
                    alertRemoved: 'Сповіщення видалено',
                    localPricePrefix: 'Місцева ціна:',
                    noPriceInRegion: 'Немає прямої ціни в',
                    noDirectStore: 'Немає в сторі',
                    bestShort: 'Найкраща:',
                    noPriceModalDesc: 'Прямої купівлі Xbox Store у цьому регіоні немає. Орієнтуйтеся на найкращу ціну праворуч або оберіть PL, TR, KR чи JP.',
                    loadingStatus: 'Завантаження prices.json…',
                    offlineStatus: 'Помилка завантаження',
                    liveStatus: (n, dt) => `${n} LIVE · ${dt}`,
                    months: ['Січ', 'Лют', 'Бер', 'Кві', 'Тра', 'Чер', 'Лип', 'Сер', 'Вер', 'Жов', 'Лис', 'Гру']
                },
                en: {
                    profile: 'Profile',
                    regionLabel: 'Region',
                    currencyLabel: 'Currency',
                    langLabel: 'Language',
                    search: 'Search games or BigId...',
                    tabAll: 'All Games',
                    tabDeals: 'Deals',
                    tabGamePass: 'Game Pass',
                    tabWishlist: 'Wishlist',
                    budgetAll: 'Any budget',
                    budgetUnder: 'Under',
                    sortDiscount: 'Biggest Discount',
                    sortPriceAsc: 'Lowest Price',
                    sortPriceDesc: 'Highest Price',
                    sortAlpha: 'Alphabetical (A-Z)',
                    resultsCount: (n) => `Results: ${n}`,
                    emptyTitle: 'No games found',
                    emptyDesc: 'Try adjusting your filters, budget tier, or search query.',
                    loadErrorTitle: 'Could not load catalog',
                    loadErrorDesc: 'Make sure prices.json is published in the repository and refresh the page.',
                    footerLoading: 'XB Price — loading live Microsoft Store prices…',
                    footerError: 'XB Price — failed to load prices.json.',
                    footerLive: (liveCount, updatedStr) => `XB Price — live Microsoft Store prices for ${liveCount} games (updated: ${updatedStr}, rates from prices.json). Xbox Store has no direct UA console pricing, so UAH is converted via exchange rates.`,
                    addFav: 'Add to Wishlist',
                    inFav: 'In Wishlist',
                    priceIn: 'Price in',
                    bestPriceLabel: 'Best price across available regions',
                    bestBadge: 'Best price',
                    compareTitle: '5-Region Price Comparison',
                    thRegion: 'Region',
                    thDiscount: 'Off',
                    thLocal: 'Local Price',
                    thConverted: 'Converted',
                    chartTitle: 'Price History (12 mo.)',
                    chartEstNote: '(estimated)',
                    lowLabel: 'Low:',
                    highLabel: 'High:',
                    alertLabel: 'Notify when price drops below',
                    alertPlaceholder: 'Example:',
                    save: 'Save',
                    remove: 'Remove',
                    alertActive: 'Active: notify below',
                    alertSaved: 'Price alert saved',
                    alertRemoved: 'Price alert removed',
                    localPricePrefix: 'Local price:',
                    noPriceInRegion: 'No direct price in',
                    noDirectStore: 'Unavailable',
                    bestShort: 'Best:',
                    noPriceModalDesc: 'No direct Xbox Store purchase is available in this region. Check the best price on the right or switch to PL, TR, KR, or JP.',
                    loadingStatus: 'Loading prices.json…',
                    offlineStatus: 'Load error',
                    liveStatus: (n, dt) => `${n} LIVE · ${dt}`,
                    months: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                }
            };

            const FALLBACK_GRADIENTS = [
                'from-emerald-800 to-zinc-950',
                'from-sky-800 to-slate-950',
                'from-indigo-800 to-zinc-950',
                'from-amber-700 to-stone-950',
                'from-rose-800 to-zinc-950',
                'from-teal-800 to-slate-950'
            ];

            const BUDGET_TIERS_PLN = [
                { id: 'all', pln: null },
                { id: '50', pln: 50 },
                { id: '100', pln: 100 },
                { id: '200', pln: 200 }
            ];

            function safeJSON(raw, fallback) {
                try {
                    const parsed = JSON.parse(raw);
                    return parsed !== null && parsed !== undefined ? parsed : fallback;
                } catch {
                    return fallback;
                }
            }

            function getAllDisplayCurrencies() {
                return [...REGIONS, ...EXTRA_CURRENCIES];
            }

            const savedRegion = localStorage.getItem(KEYS.region);
            const savedDisplayCurrency = localStorage.getItem(KEYS.displayCurrency);
            const savedLang = localStorage.getItem(KEYS.lang);

            const state = {
                region: REGIONS.some(r => r.code === savedRegion) ? savedRegion : 'PL',
                displayCurrency: getAllDisplayCurrencies().some(c => c.currency === savedDisplayCurrency) ? savedDisplayCurrency : 'PLN',
                lang: ['ru', 'ua', 'en'].includes(savedLang) ? savedLang : 'ru',
                tab: 'all',
                search: '',
                budget: 'all',
                sort: 'discount',
                wishlist: safeJSON(localStorage.getItem(KEYS.wishlist), []),
                alerts: safeJSON(localStorage.getItem(KEYS.alerts), {}),
                selectedGameId: null,
                liveLoaded: false,
                liveLoadFailed: false,
                updatedAt: null,
                liveRates: {}
            };

            let gamesList = [];
            let chartInstance = null;

            function t(key) {
                return (I18N[state.lang] && I18N[state.lang][key]) || I18N.ru[key] || key;
            }

            function escapeHtml(val) {
                return String(val ?? '')
                    .replace(/&/g, '&amp;')
                    .replace(/</g, '&lt;')
                    .replace(/>/g, '&gt;')
                    .replace(/"/g, '&quot;')
                    .replace(/'/g, '&#39;');
            }

            function getRegion(code) {
                return REGIONS.find(r => r.code === code) || REGIONS[0];
            }

            function getDisplayCurrencyObj() {
                return getAllDisplayCurrencies().find(c => c.currency === state.displayCurrency) || REGIONS[0];
            }

            function getCurrencyObj(code) {
                const found = getAllDisplayCurrencies().find(c => c.currency === code);
                if (found) return found;
                return { code, currency: code, symbol: code, rateFromUSD: state.liveRates[code] || 1 };
            }

            function getRateForCurrency(code) {
                if (state.liveRates[code] && state.liveRates[code] > 0) return state.liveRates[code];
                const obj = getAllDisplayCurrencies().find(c => c.currency === code);
                return obj ? obj.rateFromUSD : null;
            }

            function makeInitials(name) {
                const words = String(name || '').replace(/[^\p{L}\p{N}\s]/gu, '').trim().split(/\s+/).filter(Boolean);
                if (words.length === 0) return 'XB';
                if (words.length === 1) return words[0].slice(0, 3).toUpperCase();
                return words.slice(0, 3).map(w => w[0]).join('').toUpperCase();
            }

            function pickGradient(seedStr) {
                let hash = 0;
                const s = String(seedStr || '');
                for (let i = 0; i < s.length; i++) {
                    hash = (hash * 31 + s.charCodeAt(i)) >>> 0;
                }
                return FALLBACK_GRADIENTS[hash % FALLBACK_GRADIENTS.length];
            }

            function parseUpdatedDate(raw) {
                if (!raw) return null;
                const str = String(raw);
                const iso = str.includes('T') ? str : str.replace(' ', 'T').replace(' UTC', 'Z');
                const d = new Date(iso);
                return Number.isNaN(d.getTime()) ? null : d;
            }

            function formatUpdatedShort(raw) {
                const d = parseUpdatedDate(raw);
                if (!d) return String(raw || '');
                return new Intl.DateTimeFormat(state.lang === 'en' ? 'en-GB' : 'ru-RU', {
                    day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'
                }).format(d);
            }

            function formatUpdatedFull(raw) {
                const d = parseUpdatedDate(raw);
                if (!d) return String(raw || '');
                return new Intl.DateTimeFormat(state.lang === 'en' ? 'en-GB' : 'ru-RU', {
                    day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit'
                }).format(d);
            }

            function getGamePriceInRegion(game, regionObj) {
                const liveEntry = game.livePrices && game.livePrices[regionObj.code];
                if (liveEntry && Number(liveEntry.price) > 0) {
                    const currCode = liveEntry.currency || regionObj.currency;
                    const currObj = getCurrencyObj(currCode);
                    const rate = getRateForCurrency(currCode);
                    const localCurrent = Number(liveEntry.price);
                    const localOriginal = Number(liveEntry.msrp) > 0 ? Number(liveEntry.msrp) : localCurrent;
                    const discount = localOriginal > localCurrent
                        ? Math.round((1 - localCurrent / localOriginal) * 100)
                        : 0;
                    return {
                        available: true,
                        discount,
                        localOriginal,
                        localCurrent,
                        usdOriginal: rate ? localOriginal / rate : null,
                        usdCurrent: rate ? localCurrent / rate : null,
                        currencyObj: currObj
                    };
                }
                return {
                    available: false,
                    discount: 0,
                    localOriginal: null,
                    localCurrent: null,
                    usdOriginal: null,
                    usdCurrent: null,
                    currencyObj: regionObj
                };
            }

            function getBestAvailablePrice(game) {
                let best = null;
                for (const r of REGIONS) {
                    const p = getGamePriceInRegion(game, r);
                    if (!p.available || p.usdCurrent == null) continue;
                    if (!best || p.usdCurrent < best.usdCurrent) {
                        best = { region: r, ...p };
                    }
                }
                return best;
            }

            function convertUsdToCurrency(usd, currencyObj) {
                if (usd == null || !Number.isFinite(Number(usd))) return null;
                return Number(usd) * currencyObj.rateFromUSD;
            }

            function formatMoney(amount, currencyObj) {
                if (amount == null || !Number.isFinite(Number(amount))) return '—';
                const noDecimals = ['KRW', 'JPY'].includes(currencyObj.currency);
                const num = Number(amount).toLocaleString(state.lang === 'en' ? 'en-US' : 'ru-RU', {
                    minimumFractionDigits: noDecimals ? 0 : 2,
                    maximumFractionDigits: noDecimals ? 0 : 2
                });
                return `${num} ${currencyObj.symbol}`;
            }

            function plnToSelectedCurrency(plnAmount) {
                const plnRegion = getRegion('PL');
                const displayObj = getDisplayCurrencyObj();
                const usd = plnAmount / plnRegion.rateFromUSD;
                return Math.round(usd * displayObj.rateFromUSD);
            }

            function showToast(msg) {
                const container = document.getElementById('toastContainer');
                const el = document.createElement('div');
                el.className = 'pointer-events-auto px-4 py-2.5 rounded-xl bg-elevated border border-xbox-light text-white text-sm font-medium shadow-xl transition-all duration-300';
                el.textContent = msg;
                container.appendChild(el);
                setTimeout(() => {
                    el.style.opacity = '0';
                    el.style.transform = 'translateY(8px)';
                    setTimeout(() => el.remove(), 300);
                }, 2600);
            }

            function updateStatusUI() {
                const statusEl = document.getElementById('liveStatusText');
                const footerEl = document.getElementById('footerText');
                if (state.liveLoaded) {
                    statusEl.innerHTML = `<span class="inline-block w-1.5 h-1.5 rounded-full bg-xbox-light mr-1 align-middle"></span>${escapeHtml(t('liveStatus')(gamesList.length, formatUpdatedShort(state.updatedAt)))}`;
                    footerEl.textContent = t('footerLive')(gamesList.length, formatUpdatedFull(state.updatedAt));
                } else if (state.liveLoadFailed) {
                    statusEl.innerHTML = `<span class="inline-block w-1.5 h-1.5 rounded-full bg-red-400 mr-1 align-middle"></span>${escapeHtml(t('offlineStatus'))}`;
                    footerEl.textContent = t('footerError');
                } else {
                    statusEl.textContent = t('loadingStatus');
                    footerEl.textContent = t('footerLoading');
                }
            }

            function renderRegionSelect() {
                const sel = document.getElementById('regionSelect');
                sel.innerHTML = REGIONS.map(r =>
                    `<option value="${r.code}" class="bg-[#161616] text-white" ${r.code === state.region ? 'selected' : ''}>${r.flag} ${escapeHtml(r.names[state.lang])}</option>`
                ).join('');
            }

            function renderDisplayCurrencySelect() {
                const sel = document.getElementById('displayCurrencySelect');
                sel.innerHTML = getAllDisplayCurrencies().map(c =>
                    `<option value="${c.currency}" class="bg-[#161616] text-white" ${c.currency === state.displayCurrency ? 'selected' : ''}>${escapeHtml(c.currency)} (${escapeHtml(c.symbol)})</option>`
                ).join('');
            }

            function renderSortSelect() {
                const sel = document.getElementById('sortSelect');
                sel.innerHTML = `
                    <option value="discount" class="bg-[#161616]" ${state.sort === 'discount' ? 'selected' : ''}>${t('sortDiscount')}</option>
                    <option value="priceAsc" class="bg-[#161616]" ${state.sort === 'priceAsc' ? 'selected' : ''}>${t('sortPriceAsc')}</option>
                    <option value="priceDesc" class="bg-[#161616]" ${state.sort === 'priceDesc' ? 'selected' : ''}>${t('sortPriceDesc')}</option>
                    <option value="alpha" class="bg-[#161616]" ${state.sort === 'alpha' ? 'selected' : ''}>${t('sortAlpha')}</option>
                `;
            }

            function renderTabs() {
                const count = state.wishlist.length;
                const wishlistCountEl = document.getElementById('profileWishlistCount');
                if (wishlistCountEl) wishlistCountEl.textContent = count;
                const map = {
                    all: t('tabAll'),
                    deals: t('tabDeals'),
                    gamepass: t('tabGamePass')
                };
                document.querySelectorAll('.nav-tab').forEach(btn => {
                    const key = btn.dataset.tab;
                    btn.innerHTML = map[key] || '';
                    if (key === state.tab) {
                        btn.className = 'nav-tab px-3 sm:px-3.5 py-1.5 rounded-xl text-xs sm:text-sm font-semibold whitespace-nowrap transition cursor-pointer inline-flex items-center gap-1.5 bg-xbox text-white shadow-md shadow-xbox/25';
                    } else {
                        btn.className = 'nav-tab px-3 sm:px-3.5 py-1.5 rounded-xl text-xs sm:text-sm font-semibold whitespace-nowrap transition cursor-pointer inline-flex items-center gap-1.5 bg-card hover:bg-elevated text-gray-300 border border-border';
                    }
                });
            }

            function renderBudgetChips() {
                const displayObj = getDisplayCurrencyObj();
                const container = document.getElementById('budgetChips');
                container.innerHTML = BUDGET_TIERS_PLN.map(tier => {
                    const active = state.budget === tier.id;
                    const label = tier.pln === null
                        ? t('budgetAll')
                        : `${t('budgetUnder')} ${plnToSelectedCurrency(tier.pln).toLocaleString()} ${displayObj.symbol}`;
                    return `
                        <button
                            type="button"
                            data-budget="${tier.id}"
                            class="budget-chip px-3 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition cursor-pointer border ${
                                active
                                    ? 'bg-xbox-light/15 border-xbox-light text-xbox-light'
                                    : 'bg-card hover:bg-elevated border-border text-gray-300'
                            }"
                        >${escapeHtml(label)}</button>
                    `;
                }).join('');
            }

            function applyTranslations() {
                document.getElementById('langCode').textContent = state.lang.toUpperCase();
                document.getElementById('profileBtnLabel').textContent = t('profile');
                document.getElementById('profileRegionLabel').textContent = t('regionLabel');
                document.getElementById('profileCurrencyLabel').textContent = t('currencyLabel');
                document.getElementById('profileLangLabel').textContent = t('langLabel');
                document.getElementById('profileWishlistLabel').textContent = t('tabWishlist');
                document.querySelectorAll('.search-input').forEach(inp => { inp.placeholder = t('search'); });
                document.getElementById('thRegion').textContent = t('thRegion');
                document.getElementById('thDiscount').textContent = t('thDiscount');
                document.getElementById('thLocal').textContent = t('thLocal');
                document.getElementById('thConverted').textContent = t('thConverted');
                document.getElementById('saveAlertBtn').textContent = t('save');
                document.getElementById('removeAlertBtn').textContent = t('remove');
                updateStatusUI();
                renderRegionSelect();
                renderDisplayCurrencySelect();
                renderSortSelect();
                renderTabs();
                renderBudgetChips();
            }

            function renderGames() {
                const grid = document.getElementById('gamesGrid');
                const empty = document.getElementById('emptyState');
                const regionObj = getRegion(state.region);
                const displayObj = getDisplayCurrencyObj();

                if (state.liveLoadFailed) {
                    document.getElementById('emptyTitle').textContent = t('loadErrorTitle');
                    document.getElementById('emptyDesc').textContent = t('loadErrorDesc');
                    document.getElementById('resultCounter').textContent = t('resultsCount')(0);
                    grid.innerHTML = '';
                    empty.classList.remove('hidden');
                    empty.classList.add('flex');
                    return;
                }

                document.getElementById('emptyTitle').textContent = t('emptyTitle');
                document.getElementById('emptyDesc').textContent = t('emptyDesc');

                let items = [...gamesList];

                if (state.tab === 'deals') items = items.filter(g => g.isNewDeal);
                else if (state.tab === 'gamepass') items = items.filter(g => g.gamePass);
                else if (state.tab === 'wishlist') items = items.filter(g => state.wishlist.includes(g.id));

                const q = state.search.trim().toLowerCase();
                if (q) {
                    items = items.filter(g =>
                        g.title.toLowerCase().includes(q) ||
                        (g.bigId && g.bigId.toLowerCase().includes(q))
                    );
                }

                if (state.budget !== 'all') {
                    const tier = BUDGET_TIERS_PLN.find(b => b.id === state.budget);
                    if (tier && tier.pln !== null) {
                        const maxDisplay = plnToSelectedCurrency(tier.pln);
                        items = items.filter(g => {
                            const p = getGamePriceInRegion(g, regionObj);
                            const ref = p.available ? p : getBestAvailablePrice(g);
                            if (!ref || ref.usdCurrent == null) return false;
                            return convertUsdToCurrency(ref.usdCurrent, displayObj) <= maxDisplay;
                        });
                    }
                }

                if (state.sort === 'discount') {
                    items.sort((a, b) => {
                        const pa = getGamePriceInRegion(a, regionObj);
                        const pb = getGamePriceInRegion(b, regionObj);
                        const da = pa.available ? pa.discount : (getBestAvailablePrice(a)?.discount ?? -1);
                        const db = pb.available ? pb.discount : (getBestAvailablePrice(b)?.discount ?? -1);
                        if (db !== da) return db - da;
                        return a.title.localeCompare(b.title);
                    });
                } else if (state.sort === 'priceAsc') {
                    items.sort((a, b) => {
                        const pa = getGamePriceInRegion(a, regionObj);
                        const pb = getGamePriceInRegion(b, regionObj);
                        const va = (pa.available ? pa.usdCurrent : getBestAvailablePrice(a)?.usdCurrent) ?? Infinity;
                        const vb = (pb.available ? pb.usdCurrent : getBestAvailablePrice(b)?.usdCurrent) ?? Infinity;
                        return va - vb;
                    });
                } else if (state.sort === 'priceDesc') {
                    items.sort((a, b) => {
                        const pa = getGamePriceInRegion(a, regionObj);
                        const pb = getGamePriceInRegion(b, regionObj);
                        const va = (pa.available ? pa.usdCurrent : getBestAvailablePrice(a)?.usdCurrent) ?? -Infinity;
                        const vb = (pb.available ? pb.usdCurrent : getBestAvailablePrice(b)?.usdCurrent) ?? -Infinity;
                        return vb - va;
                    });
                } else if (state.sort === 'alpha') {
                    items.sort((a, b) => a.title.localeCompare(b.title));
                }

                document.getElementById('resultCounter').textContent = t('resultsCount')(items.length);

                if (items.length === 0) {
                    grid.innerHTML = '';
                    if (state.liveLoaded) {
                        empty.classList.remove('hidden');
                        empty.classList.add('flex');
                    } else {
                        empty.classList.add('hidden');
                        empty.classList.remove('flex');
                    }
                    return;
                }

                empty.classList.add('hidden');
                empty.classList.remove('flex');

                grid.innerHTML = items.map(game => {
                    const p = getGamePriceInRegion(game, regionObj);
                    const best = !p.available ? getBestAvailablePrice(game) : null;
                    const displayCurrent = p.available ? convertUsdToCurrency(p.usdCurrent, displayObj) : null;
                    const displayOriginal = p.available ? convertUsdToCurrency(p.usdOriginal, displayObj) : null;
                    const isFav = state.wishlist.includes(game.id);
                    const badgeDiscount = p.available ? p.discount : (best ? best.discount : 0);

                    const imgTag = game.image
                        ? `<img src="${escapeHtml(game.image)}" alt="${escapeHtml(game.title)}" loading="lazy" decoding="async" class="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" onerror="this.style.display='none';">`
                        : '';

                    let priceBlockHtml = '';
                    if (p.available) {
                        priceBlockHtml = `
                            <div class="text-xs sm:text-sm font-extrabold text-white">${escapeHtml(formatMoney(displayCurrent, displayObj))}</div>
                            ${p.discount > 0
                                ? `<div class="text-[10px] sm:text-[11px] text-gray-500 line-through">${escapeHtml(formatMoney(displayOriginal, displayObj))}</div>`
                                : `<div class="text-[10px] sm:text-[11px] text-transparent select-none">-</div>`
                            }
                        `;
                    } else if (best) {
                        const bestConverted = convertUsdToCurrency(best.usdCurrent, displayObj);
                        priceBlockHtml = `
                            <div class="text-[11px] sm:text-xs font-semibold text-gray-400">${escapeHtml(t('noPriceInRegion'))} ${escapeHtml(regionObj.code)}</div>
                            <div class="text-[10px] sm:text-[11px] font-bold text-xbox-light">${escapeHtml(t('bestShort'))} ${best.region.flag} ${escapeHtml(formatMoney(bestConverted, displayObj))}</div>
                        `;
                    } else {
                        priceBlockHtml = `
                            <div class="text-xs font-semibold text-gray-500">${escapeHtml(t('noDirectStore'))}</div>
                            <div class="text-[10px] sm:text-[11px] text-transparent select-none">-</div>
                        `;
                    }

                    return `
                        <article
                            data-id="${escapeHtml(game.id)}"
                            class="game-card group bg-card hover:bg-elevated border border-border hover:border-xbox-light/60 rounded-2xl overflow-hidden flex flex-col transition-all duration-200 cursor-pointer"
                        >
                            <div class="relative aspect-[3/4] sm:aspect-[4/5] bg-gradient-to-br ${escapeHtml(game.gradient)} flex items-center justify-center overflow-hidden">
                                <span class="text-3xl sm:text-4xl font-black text-white/15 tracking-tighter select-none">${escapeHtml(game.initials)}</span>
                                ${imgTag}
                                <div class="absolute inset-0 bg-gradient-to-t from-[#161616]/85 via-transparent to-black/25 pointer-events-none"></div>

                                <div class="absolute top-2 left-2 z-10 flex flex-col items-start gap-1">
                                    ${badgeDiscount > 0 ? `<span class="px-1.5 py-0.5 rounded-md bg-xbox-light text-white text-[11px] font-extrabold leading-none shadow">-${badgeDiscount}%</span>` : ''}
                                </div>

                                <button
                                    type="button"
                                    data-fav="${escapeHtml(game.id)}"
                                    aria-label="Toggle wishlist"
                                    class="fav-btn absolute top-2 right-2 z-10 w-7 h-7 rounded-full bg-black/55 hover:bg-black/85 flex items-center justify-center border border-white/10 transition cursor-pointer"
                                >
                                    <svg class="w-3.5 h-3.5 ${isFav ? 'text-red-500 fill-red-500' : 'text-white'}" viewBox="0 0 24 24" fill="${isFav ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                        <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>
                                    </svg>
                                </button>

                                ${game.gamePass ? `
                                <div class="absolute bottom-2 left-2 z-10">
                                    <span class="px-1.5 py-0.5 rounded bg-xbox text-white text-[9px] font-bold uppercase tracking-wider shadow">Game Pass</span>
                                </div>` : ''}
                            </div>

                            <div class="p-2.5 sm:p-3 flex-1 flex flex-col justify-between gap-2">
                                <h3 class="text-xs sm:text-sm font-bold text-white line-clamp-2 leading-snug">${escapeHtml(game.title)}</h3>
                                <div class="pt-1.5 border-t border-border/60">
                                    ${priceBlockHtml}
                                </div>
                            </div>
                        </article>
                    `;
                }).join('');
            }

            function openModal(gameId) {
                const game = gamesList.find(g => g.id === gameId);
                if (!game) return;
                state.selectedGameId = game.id;

                const regionObj = getRegion(state.region);
                const displayObj = getDisplayCurrencyObj();
                const p = getGamePriceInRegion(game, regionObj);
                const bestAvailable = getBestAvailablePrice(game);
                const displayCurrent = p.available ? convertUsdToCurrency(p.usdCurrent, displayObj) : null;
                const displayOriginal = p.available ? convertUsdToCurrency(p.usdOriginal, displayObj) : null;
                const isFav = state.wishlist.includes(game.id);

                const banner = document.getElementById('modalBanner');
                banner.className = `relative p-5 sm:p-6 min-h-[190px] flex flex-col justify-end overflow-hidden rounded-t-2xl bg-gradient-to-br ${game.gradient}`;
                const img = document.getElementById('modalBannerImg');
                const bannerUrl = game.banner || game.image;
                if (bannerUrl) {
                    img.src = bannerUrl;
                    img.alt = game.title;
                    img.classList.remove('hidden');
                    img.onerror = () => {
                        if (game.image && img.src !== game.image) {
                            img.src = game.image;
                        } else {
                            img.classList.add('hidden');
                        }
                    };
                } else {
                    img.classList.add('hidden');
                }

                // Без плашки с ID товара из Microsoft Store
                document.getElementById('modalBadges').innerHTML = `
                    ${game.category ? `<span class="px-2 py-0.5 rounded-md bg-black/55 border border-white/15 text-gray-200 text-[11px] font-semibold">${escapeHtml(game.category)}</span>` : ''}
                    ${game.gamePass ? `<span class="px-2 py-0.5 rounded-md bg-xbox text-white text-[11px] font-bold uppercase">Game Pass</span>` : ''}
                `;

                document.getElementById('modalTitle').textContent = game.title;
                updateModalFavBtn(isFav);

                document.getElementById('modalPriceRegionLabel').textContent = `${t('priceIn')} ${regionObj.flag} ${regionObj.names[state.lang]}`;
                const currEl = document.getElementById('modalCurrentPrice');
                const oldEl = document.getElementById('modalOldPrice');
                const pillEl = document.getElementById('modalDiscountPill');
                const localHintEl = document.getElementById('modalLocalPriceHint');

                if (p.available) {
                    currEl.className = 'text-2xl sm:text-3xl font-extrabold text-white';
                    currEl.textContent = formatMoney(displayCurrent, displayObj);
                    if (p.discount > 0) {
                        oldEl.textContent = formatMoney(displayOriginal, displayObj);
                        oldEl.classList.remove('hidden');
                        pillEl.textContent = `-${p.discount}%`;
                        pillEl.classList.remove('hidden');
                    } else {
                        oldEl.classList.add('hidden');
                        pillEl.classList.add('hidden');
                    }
                    if (p.currencyObj.currency !== displayObj.currency) {
                        localHintEl.textContent = `${t('localPricePrefix')} ${formatMoney(p.localCurrent, p.currencyObj)}`;
                        localHintEl.classList.remove('hidden');
                    } else {
                        localHintEl.classList.add('hidden');
                    }
                } else {
                    currEl.className = 'text-lg sm:text-xl font-bold text-gray-300';
                    currEl.textContent = t('noDirectStore');
                    oldEl.classList.add('hidden');
                    pillEl.classList.add('hidden');
                    localHintEl.textContent = t('noPriceModalDesc');
                    localHintEl.classList.remove('hidden');
                }

                document.getElementById('modalCompareTitle').textContent = t('compareTitle');
                const allRows = REGIONS.map(r => {
                    const rp = getGamePriceInRegion(game, r);
                    const converted = rp.available ? convertUsdToCurrency(rp.usdCurrent, displayObj) : null;
                    return { region: r, ...rp, converted };
                });

                const availableRows = allRows.filter(r => r.available && r.converted != null).sort((a, b) => a.converted - b.converted);
                const unavailableRows = allRows.filter(r => !r.available || r.converted == null);
                const comparisons = [...availableRows, ...unavailableRows];

                const best = availableRows[0] || null;
                document.getElementById('modalBestRegionLabel').textContent = t('bestPriceLabel');
                document.getElementById('modalBestRegionPrice').textContent = best
                    ? `${best.region.flag} ${formatMoney(best.converted, displayObj)}`
                    : '—';

                document.getElementById('compareTableBody').innerHTML = comparisons.map((row, i) => {
                    const isBest = row.available && i === 0;
                    const isCurrent = row.region.code === state.region;
                    if (!row.available) {
                        return `
                            <tr class="text-gray-500">
                                <td class="py-2.5 px-3 sm:px-4 whitespace-nowrap">
                                    <span class="mr-1.5">${row.region.flag}</span>
                                    <span>${escapeHtml(row.region.names[state.lang])}</span>
                                </td>
                                <td class="py-2.5 px-2 text-center whitespace-nowrap">—</td>
                                <td class="py-2.5 px-3 sm:px-4 text-right whitespace-nowrap text-xs">${escapeHtml(t('noDirectStore'))}</td>
                                <td class="py-2.5 px-3 sm:px-4 text-right whitespace-nowrap">—</td>
                            </tr>
                        `;
                    }
                    return `
                        <tr class="${isBest ? 'bg-xbox/15' : ''} ${isCurrent ? 'font-semibold text-white' : 'text-gray-200'}">
                            <td class="py-2.5 px-3 sm:px-4 whitespace-nowrap">
                                <span class="mr-1.5">${row.region.flag}</span>
                                <span>${escapeHtml(row.region.names[state.lang])}</span>
                                ${isBest ? `<span class="ml-1.5 px-1.5 py-0.5 rounded bg-xbox/30 text-xbox-light text-[10px] font-bold">${escapeHtml(t('bestBadge'))}</span>` : ''}
                            </td>
                            <td class="py-2.5 px-2 text-center whitespace-nowrap">
                                ${row.discount > 0 ? `<span class="text-xbox-light font-bold">-${row.discount}%</span>` : '<span class="text-gray-500">—</span>'}
                            </td>
                            <td class="py-2.5 px-3 sm:px-4 text-right whitespace-nowrap">${escapeHtml(formatMoney(row.localCurrent, row.currencyObj))}</td>
                            <td class="py-2.5 px-3 sm:px-4 text-right whitespace-nowrap ${isBest ? 'text-xbox-light font-bold' : ''}">${escapeHtml(formatMoney(row.converted, displayObj))}</td>
                        </tr>
                    `;
                }).join('');

                renderChart(p.available ? p : bestAvailable, displayObj, game.title.length);

                const suggestionBase = p.available
                    ? displayCurrent
                    : (bestAvailable ? convertUsdToCurrency(bestAvailable.usdCurrent, displayObj) : 100);
                document.getElementById('alertFormLabel').textContent = `${t('alertLabel')} (${displayObj.symbol})`;
                const input = document.getElementById('targetPriceInput');
                const suggestion = Math.max(1, Math.round((suggestionBase || 100) * 0.8));
                input.placeholder = `${t('alertPlaceholder')} ${suggestion}`;
                input.value = state.alerts[game.id] !== undefined ? state.alerts[game.id] : '';
                updateActiveAlertUI(game.id, displayObj);

                const modal = document.getElementById('gameModal');
                modal.classList.remove('hidden');
                modal.classList.add('flex');
                document.body.classList.add('overflow-hidden');
            }

            function closeModal() {
                const modal = document.getElementById('gameModal');
                modal.classList.add('hidden');
                modal.classList.remove('flex');
                document.body.classList.remove('overflow-hidden');
                state.selectedGameId = null;
            }

            function updateModalFavBtn(isFav) {
                const btn = document.getElementById('modalFavBtn');
                btn.className = isFav
                    ? 'inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold transition cursor-pointer border bg-red-500/20 border-red-400/50 text-red-100 hover:bg-red-500/30'
                    : 'inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold transition cursor-pointer border bg-black/55 border-white/20 text-white hover:bg-black/80';
                btn.innerHTML = `
                    <svg class="w-4 h-4 ${isFav ? 'text-red-400 fill-red-400' : ''}" viewBox="0 0 24 24" fill="${isFav ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>
                    </svg>
                    <span>${escapeHtml(isFav ? t('inFav') : t('addFav'))}</span>
                `;
            }

            function updateActiveAlertUI(gameId, currencyObj) {
                const row = document.getElementById('activeAlertRow');
                const val = state.alerts[gameId];
                if (val !== undefined) {
                    document.getElementById('activeAlertText').textContent = `${t('alertActive')} ${val} ${currencyObj.symbol}`;
                    row.classList.remove('hidden');
                } else {
                    row.classList.add('hidden');
                }
            }

            function renderChart(priceSource, displayObj, seed) {
                const canvas = document.getElementById('priceHistoryChart');
                if (!canvas || typeof Chart === 'undefined') return;
                if (chartInstance) {
                    chartInstance.destroy();
                    chartInstance = null;
                }
                document.getElementById('modalChartTitle').textContent = t('chartTitle');
                document.getElementById('modalChartNote').textContent = t('chartEstNote');

                if (!priceSource || priceSource.usdCurrent == null) {
                    document.getElementById('statLow').textContent = '';
                    document.getElementById('statHigh').textContent = '';
                    return;
                }

                const full = convertUsdToCurrency(priceSource.usdOriginal, displayObj);
                const curr = convertUsdToCurrency(priceSource.usdCurrent, displayObj);
                const series = [
                    full,
                    full,
                    full * (0.85 - (seed % 3) * 0.05),
                    full,
                    full * 0.78,
                    full * 0.78,
                    full,
                    full * (0.70 - (seed % 4) * 0.04),
                    full * 0.90,
                    full,
                    full * 0.80,
                    curr
                ].map(v => Number(Math.max(curr * 0.92, v).toFixed(2)));

                const minPrice = Math.min(...series);
                const maxPrice = Math.max(...series);
                document.getElementById('statLow').textContent = `${t('lowLabel')} ${formatMoney(minPrice, displayObj)}`;
                document.getElementById('statHigh').textContent = `${t('highLabel')} ${formatMoney(maxPrice, displayObj)}`;

                chartInstance = new Chart(canvas.getContext('2d'), {
                    type: 'line',
                    data: {
                        labels: t('months'),
                        datasets: [{
                            label: displayObj.currency,
                            data: series,
                            borderColor: '#16A34A',
                            backgroundColor: 'rgba(22, 163, 74, 0.15)',
                            borderWidth: 2.5,
                            pointRadius: 3.5,
                            pointHoverRadius: 6,
                            pointBackgroundColor: '#16A34A',
                            stepped: 'before',
                            fill: true
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false },
                            tooltip: {
                                backgroundColor: '#222222',
                                borderColor: '#2A2A2A',
                                borderWidth: 1,
                                titleColor: '#FFFFFF',
                                bodyColor: '#16A34A',
                                callbacks: { label: ctx => formatMoney(ctx.parsed.y, displayObj) }
                            }
                        },
                        scales: {
                            x: {
                                grid: { color: 'rgba(255,255,255,0.05)' },
                                ticks: { color: '#9CA3AF', font: { size: 11 } }
                            },
                            y: {
                                grid: { color: 'rgba(255,255,255,0.05)' },
                                ticks: {
                                    color: '#9CA3AF',
                                    font: { size: 11 },
                                    callback: val => `${val} ${displayObj.symbol}`
                                }
                            }
                        }
                    }
                });
            }

            async function loadPricesJson() {
                try {
                    const resp = await fetch(`./prices.json?t=${Date.now()}`, { cache: 'no-store' });
                    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
                    const data = await resp.json();

                    const ratesValues = data && data.rates && data.rates.values;
                    if (ratesValues && typeof ratesValues === 'object') {
                        state.liveRates = { ...ratesValues };
                        for (const c of getAllDisplayCurrencies()) {
                            const val = Number(ratesValues[c.currency]);
                            if (Number.isFinite(val) && val > 0) c.rateFromUSD = val;
                        }
                    }

                    const liveGames = (data && data.games) || {};
                    const parsed = [];
                    for (const [bigId, info] of Object.entries(liveGames)) {
                        const prices = (info && info.prices) || {};
                        const hasAnyDiscount = Object.values(prices).some(
                            entry => entry && Number(entry.msrp) > Number(entry.price) && Number(entry.price) > 0
                        );
                        const title = (info && info.name) || bigId;
                        parsed.push({
                            id: bigId.toLowerCase(),
                            bigId,
                            title,
                            initials: makeInitials(title),
                            image: (info && info.image) || '',
                            banner: (info && (info.banner || info.image)) || '',
                            category: (info && info.category) || '',
                            gamePass: Boolean(info && info.gamePass),
                            isNewDeal: hasAnyDiscount,
                            gradient: pickGradient(bigId),
                            livePrices: prices
                        });
                    }

                    gamesList = parsed;
                    state.liveLoaded = true;
                    state.liveLoadFailed = false;
                    state.updatedAt = data.updated_at || null;
                } catch {
                    gamesList = [];
                    state.liveLoaded = false;
                    state.liveLoadFailed = true;
                }

                updateStatusUI();
                renderBudgetChips();
                renderGames();
                if (state.selectedGameId) openModal(state.selectedGameId);
            }

            function toggleWishlist(gameId) {
                const idx = state.wishlist.indexOf(gameId);
                if (idx >= 0) state.wishlist.splice(idx, 1);
                else state.wishlist.push(gameId);
                localStorage.setItem(KEYS.wishlist, JSON.stringify(state.wishlist));
                renderTabs();
                renderGames();
                if (state.selectedGameId === gameId) {
                    updateModalFavBtn(state.wishlist.includes(gameId));
                }
            }

            const profileMenuBtn = document.getElementById('profileMenuBtn');
            const profileDropdown = document.getElementById('profileDropdown');
            const profileMenuWrapper = document.getElementById('profileMenuWrapper');

            function closeProfileMenu() {
                profileDropdown.classList.add('hidden');
                profileMenuBtn.setAttribute('aria-expanded', 'false');
            }

            profileMenuBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                const isHidden = profileDropdown.classList.contains('hidden');
                profileDropdown.classList.toggle('hidden', !isHidden);
                profileMenuBtn.setAttribute('aria-expanded', String(isHidden));
            });

            document.addEventListener('click', (e) => {
                if (!profileMenuWrapper.contains(e.target)) closeProfileMenu();
            });

            document.getElementById('profileWishlistBtn').addEventListener('click', () => {
                state.tab = 'wishlist';
                renderTabs();
                renderGames();
                closeProfileMenu();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            });

            document.getElementById('logoHomeBtn').addEventListener('click', () => {
                state.tab = 'all';
                state.budget = 'all';
                state.search = '';
                document.querySelectorAll('.search-input').forEach(i => { i.value = ''; });
                renderTabs();
                renderBudgetChips();
                renderGames();
            });

            document.getElementById('regionSelect').addEventListener('change', e => {
                state.region = e.target.value;
                localStorage.setItem(KEYS.region, state.region);
                renderGames();
                if (state.selectedGameId) openModal(state.selectedGameId);
            });

            document.getElementById('displayCurrencySelect').addEventListener('change', e => {
                state.displayCurrency = e.target.value;
                localStorage.setItem(KEYS.displayCurrency, state.displayCurrency);
                renderBudgetChips();
                renderGames();
                if (state.selectedGameId) openModal(state.selectedGameId);
            });

            document.getElementById('langToggleBtn').addEventListener('click', () => {
                const order = ['ru', 'ua', 'en'];
                state.lang = order[(order.indexOf(state.lang) + 1) % order.length];
                localStorage.setItem(KEYS.lang, state.lang);
                applyTranslations();
                renderGames();
                if (state.selectedGameId) openModal(state.selectedGameId);
            });

            document.querySelectorAll('.search-input').forEach(inp => {
                inp.addEventListener('input', e => {
                    state.search = e.target.value;
                    document.querySelectorAll('.search-input').forEach(other => {
                        if (other !== e.target) other.value = state.search;
                    });
                    renderGames();
                });
            });

            document.querySelectorAll('.nav-tab').forEach(btn => {
                btn.addEventListener('click', () => {
                    state.tab = btn.dataset.tab;
                    renderTabs();
                    renderGames();
                });
            });

            document.getElementById('budgetChips').addEventListener('click', e => {
                const chip = e.target.closest('.budget-chip');
                if (!chip) return;
                state.budget = chip.dataset.budget;
                renderBudgetChips();
                renderGames();
            });

            document.getElementById('sortSelect').addEventListener('change', e => {
                state.sort = e.target.value;
                renderGames();
            });

            document.getElementById('gamesGrid').addEventListener('click', e => {
                const favBtn = e.target.closest('.fav-btn');
                if (favBtn) {
                    e.stopPropagation();
                    toggleWishlist(favBtn.dataset.fav);
                    return;
                }
                const card = e.target.closest('.game-card');
                if (card) openModal(card.dataset.id);
            });

            document.getElementById('closeModalBtn').addEventListener('click', closeModal);
            document.getElementById('gameModal').addEventListener('click', e => {
                if (e.target.id === 'gameModal') closeModal();
            });
            document.addEventListener('keydown', e => {
                if (e.key === 'Escape') {
                    closeProfileMenu();
                    if (state.selectedGameId) closeModal();
                }
            });

            document.getElementById('modalFavBtn').addEventListener('click', () => {
                if (state.selectedGameId) toggleWishlist(state.selectedGameId);
            });

            document.getElementById('alertForm').addEventListener('submit', e => {
                e.preventDefault();
                if (!state.selectedGameId) return;
                const val = parseFloat(document.getElementById('targetPriceInput').value);
                if (isNaN(val) || val <= 0) return;
                state.alerts[state.selectedGameId] = Number(val.toFixed(2));
                localStorage.setItem(KEYS.alerts, JSON.stringify(state.alerts));
                updateActiveAlertUI(state.selectedGameId, getDisplayCurrencyObj());
                showToast(t('alertSaved'));
            });

            document.getElementById('removeAlertBtn').addEventListener('click', () => {
                if (!state.selectedGameId) return;
                delete state.alerts[state.selectedGameId];
                localStorage.setItem(KEYS.alerts, JSON.stringify(state.alerts));
                document.getElementById('targetPriceInput').value = '';
                updateActiveAlertUI(state.selectedGameId, getDisplayCurrencyObj());
                showToast(t('alertRemoved'));
            });

            applyTranslations();
            renderGames();
            loadPricesJson();
        });
    </script>
</body>
</html>
