import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { initLoggerFromEnv, logger } from '@nordreview/shared'
import App from './App.vue'
import router from './router'
import '@brand/colors.css'
import './styles/global.css'

initLoggerFromEnv()
logger.info('App', `NordReview web boot (log level=${logger.getMinLevel()})`)

router.afterEach((to) => {
  logger.debug('Router', `→ ${to.fullPath}`)
})

createApp(App).use(createPinia()).use(router).mount('#app')
