import { createApp } from 'vue'
import { createPinia } from 'pinia'
import 'element-plus/es/components/message/style/css'
import 'element-plus/es/components/message-box/style/css'
import './assets/css/admin-modern.css'
import './assets/css/public-modern.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)

// 清理旧版本可能遗留的明文登录参数（密码、验证码等）
try {
  localStorage.removeItem('login-param')
} catch {
  // 本地存储不可用时忽略
}

app.use(createPinia())
app.use(router)
app.mount('#app')
