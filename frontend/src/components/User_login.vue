<template>
  <div class="page-container">
    <h1>登录</h1>
    <div id="main">
      <h1>欢迎登录</h1>
      <p class="register">没有账号？<a href="/register">注册</a><a>|</a><a href="/file-upload">返回首页</a></p>
      <p class="p1">
        用户名:<input type="text" v-model="username" placeholder="请输入用户名" class="inp0">
      </p>
      <p class="p1">
        密&emsp;码:<input type="password" v-model="password" placeholder="请输入密码" class="inp0">
      </p>
      <p class="p1">
        <button @click="login" class="login">登录</button>
      </p>
    </div>
  </div>
</template>

<script>
import axios from 'axios';
import { ElMessage } from 'element-plus'
const open = (message) => {
ElMessage(message)
}
export default {
  data() {
    return {
      username: '',
      password: ''
    };
  },
  methods: {
login() {
  axios.post('https://u406598-a03f-bbd2df92.westc.gpuhub.com:8443/api/login/', {
    username: this.username,
    password: this.password
  }).then(response => {
    // 正确处理登录成功的情况
    if (response.status === 200) {
      const token = response.data.token;
      open('登录成功!');
      this.$store.dispatch('loginUser', token);
      this.$router.push('/file-upload'); // 假设登录后重定向到文件上传页面
    } else {
      // 如果状态码不是200，您也可以处理其他状态码
      open('登录失败: 未知的服务器响应');
    }
  }).catch(error => {
if (error.response) {
  if (error.response.status === 401) {
    open('登录失败: ' + error.response.data.message);
  } else {
    open('登录失败: ' + (error.response.data.message || '未知错误'));
  }
} else {
  open('服务器未连接');
}
});
}
}
}

</script>

<style scoped>
.page-container {
background-image: url('../assets/rose.jpg');
background-size: cover;
background-position: center;
min-height: 100vh; /* 确保至少覆盖整个视口高度 */
}
      #main{
          width: 480px;
          height: 350px;
          /*border: 1px solid #ff0000;*/
          background-color: white;
          opacity:0.9;/*透明度 0-1*/
          border-radius: 10px;
          position: absolute;
          right: 35%;
          top: 30%;
      }
      h1{
          font-size: 30px;
          font-weight: bold;
          margin-top: 30px;
          margin-left: 20px;
      }
      .register{
          margin-left: 20px;
          color:silver;
          font-size: 10px;
      }
      a{
          text-decoration: none;/*去掉文本线*/
      }
      #user{
          margin-top: 30px;
      }
      .p1{
          line-height: 50px;
          text-align: center;
      }
      .inp0{
          width: 360px;
          height: 40px;
          border-radius: 5px;
          background-color: aliceblue;
          border: 1px solid white;
          outline: none;/*获得焦点时无任何显示*/
          text-indent: 1em;/*缩进*/
          font-size: 10px;
      }

      .login{
          width: 420px;
          height: 40px;
          border-radius: 10px;
          border: 1px solid white;
          background-color: skyblue;
          font-size: 18px;
          font-weight: bold;
          color: white;
      }
      .register:hover{
          cursor:pointer;
      }


      .ribbon a:link,
      .ribbon a:visited {
          color: #000;
          text-decoration: none;
          height: 3.5em;
          overflow: hidden;
      }

      .ribbon span {
          background: #fff;
          display: inline-block;
          line-height: 3em;
          padding: 0 1.5em;
          margin-top: 0.5em;
          position: relative;
          -webkit-transition: background-color 0.2s, margin-top 0.2s;
          /* Saf3.2+, Chrome */
          -moz-transition: background-color 0.2s, margin-top 0.2s;
          /* FF4+ */
          -ms-transition: background-color 0.2s, margin-top 0.2s;
          /* IE10 */
          -o-transition: background-color 0.2s, margin-top 0.2s;
          /* Opera 10.5+ */
          transition: background-color 0.2s, margin-top 0.2s;
      }

      .ribbon a:hover span {
          background: #FFD204;
          margin-top: 0;
      }

      .ribbon span:before {
          content: "";
          position: absolute;
          top: 3em;
          left: 0;
          border-right: 0.5em solid #9B8651;
          border-bottom: 0.5em solid #fff;
      }

      .ribbon span:after {
          content: "";
          position: absolute;
          top: 3em;
          right: 0;
          border-left: 0.5em solid #9B8651;
          border-bottom: 0.5em solid #fff;
      }

      .videos span {
          width: 400px;
          margin-right: 100px;
          margin-left: 300px;
          color: #FFD204
      }
</style>
