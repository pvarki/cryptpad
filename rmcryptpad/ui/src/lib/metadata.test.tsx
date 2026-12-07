import { expect, test } from "vitest";
import { buildLoginUrl } from "./metadata";

test("buildLoginUrl returns no link while url is missing", () => {
  expect(buildLoginUrl(undefined)).toBeUndefined();
  expect(buildLoginUrl("")).toBeUndefined();
});

test("buildLoginUrl builds the login link", () => {
  expect(buildLoginUrl("https://cryptpad.example.com")).toBe(
    "https://cryptpad.example.com/login/",
  );
});
