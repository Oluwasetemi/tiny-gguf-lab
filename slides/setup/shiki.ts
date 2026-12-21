import { defineShikiSetup, ShikiSetupReturn } from '@slidev/types'

export default defineShikiSetup((): ShikiSetupReturn => {
  return {
    themes: {
      light: 'github-light',
      dark: 'github-dark',
    },
    langs: [
      'ts',
      'js',
      'vue',
      'html',
      'css',
      'shell',
      'bash',
      'py',
      'json',
      'diff',
      'markdown',
    ],
    transformers: [],
  }
})
