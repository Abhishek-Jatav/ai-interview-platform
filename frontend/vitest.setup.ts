import "@testing-library/jest-dom/vitest";

// jsdom doesn't implement matchMedia; ThemeContext reads it on mount.
Object.defineProperty(window, "matchMedia", {
  writable: true,
  value: (query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: () => {},
    removeListener: () => {},
    addEventListener: () => {},
    removeEventListener: () => {},
    dispatchEvent: () => false,
  }),
});

// jsdom doesn't implement crypto.randomUUID in all environments used here.
if (!window.crypto.randomUUID) {
  Object.defineProperty(window.crypto, "randomUUID", {
    value: () => Math.random().toString(36).slice(2),
  });
}
