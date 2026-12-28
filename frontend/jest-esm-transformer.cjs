function transformFormatsModule(sourceText) {
  return `${sourceText.replaceAll("export function ", "function ")}

module.exports = { date, dateTime, period };
`;
}

function transformFormatsTest(sourceText) {
  return sourceText
    .replace(
      'import { describe, expect, test } from "@jest/globals";',
      'const { describe, expect, test } = require("@jest/globals");'
    )
    .replace(
      'import { date, dateTime, period } from "./formats.js";',
      'const { date, dateTime, period } = require("./formats.js");'
    );
}

module.exports = {
  process(sourceText, sourcePath) {
    if (sourcePath.endsWith("src/lib/formats.js")) {
      return { code: transformFormatsModule(sourceText) };
    }

    if (sourcePath.endsWith("src/lib/formats.test.js")) {
      return { code: transformFormatsTest(sourceText) };
    }

    return { code: sourceText };
  }
};
