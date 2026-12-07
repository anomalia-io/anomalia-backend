import uiTranslations from './i18n-ui.js';
import guideTranslations1 from './i18n-guides-1.js';
import guideTranslations2 from './i18n-guides-2.js';
import guideTranslations3 from './i18n-guides-3.js';
import guideTranslations4 from './i18n-guides-4.js';
import videoTranslations from './i18n-videos.js';
import missingTranslations from './i18n-missing.js';

const TRANSLATIONS = Object.assign(
    {},
    guideTranslations1,
    guideTranslations2,
    guideTranslations3,
    guideTranslations4,
    videoTranslations,
    uiTranslations,
    missingTranslations
);

const SUPPORTED_LANGUAGES = ['en', 'es'];
const DEFAULT_LANGUAGE = 'en';
const SKIP_TAGS = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'CODE', 'PRE', 'TEXTAREA']);
const BLOCK_SELECTOR = 'p, li, td, th, h1, h2, h3, h4, h5, h6, label, button, a, span';
const INLINE_TAGS = new Set(['CODE', 'STRONG', 'EM', 'B', 'SMALL', 'BR']);
const ATTRIBUTE_SELECTOR = '[title], [placeholder], [aria-label], [alt], optgroup[label], input[type="button"][value], input[type="submit"][value]';

const processedTextNodes = new WeakSet();
let currentLanguage = DEFAULT_LANGUAGE;
let observer = null;
let initPromise = null;

function normalizeLanguage(language) {
    const value = String(language || '').toLowerCase().split('-')[0];
    return SUPPORTED_LANGUAGES.includes(value) ? value : DEFAULT_LANGUAGE;
}

function translateText(value) {
    const text = String(value ?? '');
    if (currentLanguage === 'es') return text;
    return TRANSLATIONS[text] ?? text;
}

function translateBlocks(root) {
    if (!root?.querySelectorAll) return;
    const candidates = [];
    if (root.matches?.(BLOCK_SELECTOR)) candidates.push(root);
    root.querySelectorAll(BLOCK_SELECTOR).forEach((el) => candidates.push(el));
    for (const el of candidates) {
        if (el.dataset.i18nDone === '1') continue;
        if (!Array.from(el.children).every((child) => INLINE_TAGS.has(child.tagName))) continue;
        const full = el.textContent.replace(/\s+/g, ' ').trim();
        if (!full) continue;
        const translated = translateText(full);
        if (translated === full) continue;
        el.textContent = translated;
        el.dataset.i18nDone = '1';
        if (el.firstChild) processedTextNodes.add(el.firstChild);
    }
}

function applyToNode(node) {
    if (!node) return;
    if (node.nodeType === Node.TEXT_NODE) {
        if (processedTextNodes.has(node)) return;
        processedTextNodes.add(node);
        const raw = node.nodeValue || '';
        if (!raw.trim()) return;
        const parentTag = node.parentElement?.tagName;
        if (parentTag && SKIP_TAGS.has(parentTag)) return;
        const translated = translateText(raw.trim());
        if (translated !== raw.trim()) {
            node.nodeValue = raw.replace(raw.trim(), translated);
        }
        return;
    }
    if (node.nodeType !== Node.ELEMENT_NODE && node.nodeType !== Node.DOCUMENT_NODE) return;

    translateBlocks(node);

    const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT, {
        acceptNode(candidate) {
            const parentTag = candidate.parentElement?.tagName;
            if (parentTag && SKIP_TAGS.has(parentTag)) return NodeFilter.FILTER_REJECT;
            return NodeFilter.FILTER_ACCEPT;
        }
    });
    let textNode = walker.currentNode === node ? walker.nextNode() : walker.currentNode;
    while (textNode) {
        applyToNode(textNode);
        textNode = walker.nextNode();
    }

    if (currentLanguage === 'es') return;
    node.querySelectorAll?.(ATTRIBUTE_SELECTOR).forEach((el) => {
        ['title', 'placeholder', 'aria-label', 'alt', 'label', 'value'].forEach((attr) => {
            if (!el.hasAttribute(attr)) return;
            const translated = translateText(el.getAttribute(attr));
            if (translated !== el.getAttribute(attr)) el.setAttribute(attr, translated);
        });
    });
    if (node.matches?.(ATTRIBUTE_SELECTOR)) {
        ['title', 'placeholder', 'aria-label', 'alt', 'label', 'value'].forEach((attr) => {
            if (!node.hasAttribute(attr)) return;
            const translated = translateText(node.getAttribute(attr));
            if (translated !== node.getAttribute(attr)) node.setAttribute(attr, translated);
        });
    }
}

function observeChanges(root) {
    if (observer || !root) return;
    observer = new MutationObserver((mutations) => {
        for (const mutation of mutations) {
            if (mutation.type === 'childList') {
                mutation.addedNodes.forEach(applyToNode);
            } else if (mutation.type === 'characterData') {
                applyToNode(mutation.target.parentElement || mutation.target);
            }
        }
    });
    observer.observe(root, { childList: true, subtree: true, characterData: true });
}

async function detectLanguage() {
    if (window.ANOMALIA_UI_LANGUAGE) return normalizeLanguage(window.ANOMALIA_UI_LANGUAGE);
    try {
        const res = await fetch('/api/v1/settings/language');
        if (res.ok) {
            const data = await res.json();
            return normalizeLanguage(data.language);
        }
    } catch (_) {
        return DEFAULT_LANGUAGE;
    }
    return DEFAULT_LANGUAGE;
}

export const i18n = {
    get language() {
        return currentLanguage;
    },

    t(text, params = {}) {
        const translated = translateText(text);
        return translated.replace(/\{(\w+)\}/g, (match, key) => (
            Object.prototype.hasOwnProperty.call(params, key) ? String(params[key]) : match
        ));
    },

    apply(root = document) {
        applyToNode(root);
        document.title = translateText(document.title);
        document.documentElement.lang = currentLanguage;
        return this;
    },

    async init() {
        if (initPromise) return initPromise;
        initPromise = (async () => {
            currentLanguage = await detectLanguage();
            this.apply(document);
            observeChanges(document.body);
            return this;
        })();
        return initPromise;
    }
};

export const t = (text, params) => i18n.t(text, params);

window.i18n = i18n;
window.t = t;
