export default [
  {
    ignores: ['dist/**', 'coverage/**'],
  },
  {
    files: ['**/*.{js,jsx}'],
    languageOptions: {
      ecmaVersion: 'latest',
      globals: {
        afterEach: 'readonly',
        beforeEach: 'readonly',
        CustomEvent: 'readonly',
        document: 'readonly',
        fetch: 'readonly',
        global: 'readonly',
        Headers: 'readonly',
        __PULSEFIT_DEV_FIXTURES__: 'readonly',
        jest: 'readonly',
        module: 'readonly',
        process: 'readonly',
        test: 'readonly',
        window: 'readonly',
        expect: 'readonly',
      },
      parserOptions: {
        ecmaFeatures: {
          jsx: true,
        },
        sourceType: 'module',
      },
    },
    rules: {},
  },
];
