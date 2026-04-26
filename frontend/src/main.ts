import { createApp } from 'vue';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css';
import App from './App.vue';
import router from './router'; // 引入你的路由配置文件
import store from './store';
const app = createApp(App);

app.use(ElementPlus);
app.use(router); // 使用 Vue Router
app.use(store);
app.mount('#app');
