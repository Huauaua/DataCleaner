import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'
import axios from 'axios'

const app = createApp(App)

// 配置axios
axios.defaults.baseURL = 'http://localhost:8000/api'
// 不设置全局 Content-Type,让 axios 根据数据自动设置:
// - 普通对象 → application/json
// - FormData → multipart/form-data (浏览器自动设置 boundary)

// 全局注册axios
app.config.globalProperties.$axios = axios

app.use(ElementPlus)
app.use(router)
app.mount('#app')