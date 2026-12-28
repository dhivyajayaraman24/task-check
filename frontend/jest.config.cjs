module.exports = {
  collectCoverageFrom: ["src/preview-contract.cjs", "src/lib/formats.js"],
  testEnvironment: "node",
  testMatch: ["**/__tests__/**/*.test.cjs", "**/src/lib/**/*.test.js"],
  transform: {
    "^.+\\.js$": "<rootDir>/jest-esm-transformer.cjs"
  }
};
