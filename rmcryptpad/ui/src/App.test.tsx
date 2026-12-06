import { createInstance } from "i18next";
import { cleanup, render, screen } from "@testing-library/react";
import { I18nextProvider } from "react-i18next";
import { afterAll, afterEach, beforeAll, expect, test, vi } from "vitest";

import { PRODUCT_SHORTNAME } from "./App";
import { MetaProvider } from "./lib/metadata";
import en from "./locales/en.json";
import fi from "./locales/fi.json";
import sv from "./locales/sv.json";
import { HomePage } from "./pages/HomePage";

vi.mock("./hooks/helpers/useHealthcheck", () => ({
  default: () => ({ deployment: "test" }),
}));
beforeAll(() => {
  vi.stubGlobal("matchMedia", () => ({
    matches: false,
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
  }));
});
afterEach(cleanup);
afterAll(() => vi.unstubAllGlobals());

test("PRODUCT_SHORTNAME is cryptpad", () => {
  expect(PRODUCT_SHORTNAME).toBe("cryptpad");
});

test.each([
  ["en", "Open CryptPad", "Markdown slides"],
  ["fi", "Avaa CryptPad", "Markdown-diat"],
  ["sv", "Öppna CryptPad", "Bildspel i Markdown"],
])("the %s guide opens the service login", async (language, label, slides) => {
  const i18n = createInstance();
  await i18n.init({
    lng: language,
    resources: {
      en: { cryptpad: en },
      fi: { cryptpad: fi },
      sv: { cryptpad: sv },
    },
  });
  render(
    <I18nextProvider i18n={i18n}>
      <MetaProvider
        meta={{ theme: "dark", callsign: "VIRTA", autoOpenGuides: false }}
      >
        <HomePage
          data={{
            url: "https://cryptpad.example.test/login/",
            sandbox_url: "https://sandbox.cryptpad.example.test",
          }}
        />
      </MetaProvider>
    </I18nextProvider>,
  );
  const link = screen.getByRole("link", { name: new RegExp(label) });
  expect(link.getAttribute("href")).toBe(
    "https://cryptpad.example.test/login/",
  );
  expect(link.textContent).toContain("VIRTA");
  expect(screen.getByRole("button", { name: slides })).toBeDefined();
});
