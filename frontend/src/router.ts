import { createRouter, createWebHistory } from 'vue-router';
import FileUpload from "./components/FileUpload.vue";
import User_login from "./components/User_login.vue";
import User_register from "./components/User_register.vue";
import manage from "./components/manage.vue"
const routes = [
  { path: '/', component: User_login },
  { path: '/register', component: User_register },
  { path:'/file-upload',component: FileUpload },
  { path:'/manage',component: manage },
];

const router = createRouter({
  history: createWebHistory(),
  routes
});
export default router