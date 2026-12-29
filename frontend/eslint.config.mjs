import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";
import { defineConfig, globalIgnores } from "eslint/config";

const SERVER_ONLY = "Luật game và dữ liệu nằm ở backend FastAPI (FE-02).";

// Mã FE-xx chỉ tới quy tắc trong rules/frontend.md.
export default defineConfig([
  ...nextVitals,
  ...nextTs,
  {
    files: ["src/**/*.{ts,tsx}"],
    rules: {
      "max-lines": ["error", { max: 200, skipBlankLines: true, skipComments: true }],
      "max-lines-per-function": ["error", { max: 80, skipBlankLines: true, skipComments: true }],
      complexity: ["error", 10],
      "max-params": ["error", 3],
      "max-depth": ["error", 3],
      "@typescript-eslint/no-non-null-assertion": "error",
      "@typescript-eslint/ban-ts-comment": "error",
      "no-restricted-globals": [
        "error",
        { name: "fetch", message: "Gọi API qua src/api/client.ts (FE-10)." },
        { name: "localStorage", message: "Không lưu trạng thái game ở trình duyệt (FE-11)." },
        { name: "sessionStorage", message: "Không lưu trạng thái game ở trình duyệt (FE-11)." },
      ],
      "no-restricted-syntax": [
        "error",
        { selector: "Directive[directive='use server']", message: SERVER_ONLY },
        {
          selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']",
          message: "Nội dung câu hỏi phải hiển thị dạng chữ (FE-31).",
        },
      ],
      "no-restricted-imports": [
        "error",
        { paths: ["next/headers", "next/server"].map((name) => ({ name, message: SERVER_ONLY })) },
      ],
    },
  },
  {
    files: ["src/features/**"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          paths: ["next/headers", "next/server"].map((name) => ({ name, message: SERVER_ONLY })),
          patterns: [
            {
              regex: "^\\.\\./(?!\\.\\./)|/features/",
              message: "Feature không import feature khác. Ghép chúng ở src/app (FE-03).",
            },
            { regex: "/(app|mocks)/", message: "Feature không biết app hay API giả (FE-03)." },
          ],
        },
      ],
    },
  },
  {
    files: ["src/{api,components}/**"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          patterns: [
            { regex: "/(features|app|mocks)/", message: "Lớp dưới không gọi lên lớp trên (FE-03)." },
          ],
        },
      ],
    },
  },
  {
    files: ["src/app/**/route.ts"],
    rules: {
      "no-restricted-syntax": ["error", { selector: "Program", message: SERVER_ONLY }],
    },
  },
  globalIgnores([".next/**", "out/**", "next-env.d.ts", "public/**", "src/api/schema.d.ts"]),
]);
