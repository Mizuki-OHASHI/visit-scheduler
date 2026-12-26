import js from "@eslint/js";
import nextCoreWebVitals from "eslint-config-next/core-web-vitals";
import nextTypescript from "eslint-config-next/typescript";
import prettier from "eslint-config-prettier";
import tailwindcss from "eslint-plugin-tailwindcss";
import unusedImports from "eslint-plugin-unused-imports";
import { defineConfig, globalIgnores } from "eslint/config";

export default defineConfig([
  globalIgnores([".next/**", "out/**", "build/**", "next-env.d.ts"]),
  js.configs.recommended,
  ...nextCoreWebVitals,
  ...nextTypescript,
  tailwindcss.configs.recommended,
  prettier,
  {
    files: ["**/*.{ts,tsx}"],
    plugins: { "unused-imports": unusedImports },
    settings: {
      tailwindcss: { cssConfigPath: "./src/styles/globals.css" },
      "import/resolver": { typescript: { project: "./tsconfig.json" } },
    },
    rules: {
      // 型・未定義の検査は TypeScript が行う
      "no-undef": "off",
      "@typescript-eslint/no-explicit-any": "error",
      "@typescript-eslint/no-unused-vars": ["warn", { argsIgnorePattern: "^_", varsIgnorePattern: "^_" }],
      "@typescript-eslint/no-inferrable-types": "off",
      "@typescript-eslint/no-use-before-define": "off",
      "prefer-const": "warn",
      "no-restricted-imports": ["error", { patterns: ["./", "../"] }],
      "import/no-unresolved": "error",
      "import/export": "error",
      "import/no-duplicates": "warn",
      "import/no-named-as-default": "warn",
      "import/order": [
        "warn",
        {
          "newlines-between": "always",
          alphabetize: { order: "asc" },
          groups: ["builtin", "external", "parent", "sibling", "index", "object", "type"],
          pathGroupsExcludedImportTypes: ["builtin", "object"],
        },
      ],
      "import/newline-after-import": "warn",
      "unused-imports/no-unused-imports": "error",
      // TODO: props を state に写す既存の実装が残っているため、解消するまで警告にとどめる
      "react-hooks/set-state-in-effect": "warn",
      "no-restricted-syntax": ["error", { message: "Don't declare enums", selector: "TSEnumDeclaration" }],
    },
  },
]);
