module.exports = {
  collectCoverageFrom: ['src/**/*.{js,jsx}'],
  coveragePathIgnorePatterns: ['/node_modules/'],
  testEnvironment: 'node',
  testMatch: ['<rootDir>/src/**/*.test.js'],
};
