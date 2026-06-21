module.exports = {
  extends: ['@commitlint/config-conventional'],
  rules: {
    // 1. Type rules
    'type-enum': [
      2,
      'always',
      [
        'feat',     // New feature
        'fix',      // Bug fix
        'docs',     // Documentation changes
        'style',    // Changes that do not affect the meaning of the code (white-space, formatting, missing semi-colons, etc)
        'refactor', // A code change that neither fixes a bug nor adds a feature
        'perf',     // A code change that improves performance
        'test',     // Adding missing tests or correcting existing tests
        'build',    // Changes that affect the build system or external dependencies (example scopes: gulp, broccoli, npm)
        'ci',       // Changes to our CI configuration files and scripts (example scopes: Travis, Circle, BrowserStack, SauceLabs)
        'chore',    // Other changes that don't modify src or test files
        'revert',   // Reverts a previous commit
      ],
    ],
    'type-case': [2, 'always', 'lowercase'],
    'type-empty': [2, 'never'],

    // 2. Scope rules
    'scope-case': [2, 'always', 'lowercase'],

    // 3. Subject (description) rules
    'subject-empty': [2, 'never'],
    'subject-full-stop': [2, 'never', '.'],
    'subject-case': [
      2,
      'never',
      ['sentence-case', 'start-case', 'pascal-case', 'upper-case'],
    ],

    // 4. Body and Footer rules
    'body-leading-blank': [1, 'always'],
    'footer-leading-blank': [1, 'always'],

    // 5. Length rules
    'header-max-length': [2, 'always', 72],
  },
};

