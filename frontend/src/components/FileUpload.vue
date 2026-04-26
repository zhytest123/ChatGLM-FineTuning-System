<template>
<div class="homeBox">
  <el-container style="height:100%;" direction="vertical">
  <el-header class="custom-header" style="height: 70px; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #ebebeb;">
  <div style="display: flex; align-items: center;">
    <img style="width: 100px; height: 70px; margin-right: 20px;" src="../assets/yt_logo.png" alt="忆 ta"/>
    <a href="./downloads/main_zhy.exe" download="微信数据处理.exe">点我下载exe</a>
  </div>
  <div>
    <div class="colortxt">个性化chatbot数字人平台</div>
  </div>
  <el-menu
    :default-active="activeIndex"
    class="el-menu-demo"
    mode="horizontal"
    :ellipsis="false"
    @select="handleSelect"
    style="border: none;"
  >
    <el-menu-item index="1">聊天</el-menu-item>
    <el-menu-item index="2">数据管理</el-menu-item>
  </el-menu>
  </el-header>
  <el-container>
    <el-aside width="300px">
    <!-- 文件上传 -->
      <el-tag type="primary" style="margin-top: 20px; margin-bottom: 20px;">选择上传db文件</el-tag>
      <el-upload
        class="upload-demo"
        action="https://u406598-a03f-bbd2df92.westc.gpuhub.com:8443/api/upload/"
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :headers="headers"
      >
        <el-button size="default" type="primary" style="margin-top:-10px">点击上传</el-button>
      </el-upload>
      <el-empty description="预展示数据分析六边形图" style="height:26%" />
      <el-tag type="primary" style="margin-top: 30px;">选择训练数据</el-tag>
      <!-- 表单输入 -->
      <el-form :model="form" label-width="auto" style="max-width: 250px;margin-top:20px">
        <el-form-item label="选择项">
        <el-select v-model="form.region" placeholder="请选择">
          <el-option label="备注" value="Remark" />
          <el-option label="昵称" value="NickName" />
          <el-option label="wxid" value="UserName" />
          <el-option label="默认" value="Default_choose" />
        </el-select>
        </el-form-item> 
        <!-- 文本输入框 -->
        <el-form-item label="筛选值">
        <el-input v-model="form.name" placeholder="请输入内容" />
        </el-form-item>
        <el-form-item class="form-item-center">
        <el-button size="default" type="primary" @click="onSubmit" style="center">提交</el-button>
        <el-button>取消</el-button>
        </el-form-item>
      </el-form>
      <el-tag type="primary">训练进度</el-tag>
      <el-progress :text-inside="true" :stroke-width="26" :percentage="100" />
      <div style="margin-top:25px">对话checkpoint选择</div>
        <el-select v-model="value" placeholder="Select" style="width: 240px">
          <el-option
            v-for="item in options"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>

    </el-aside>
    <el-main>
      <div class="chat-header" :style="{ height: '50px', width: '90%' ,backgroundColor: '#87CEEB'}">
        <p class="centered-text">{{ form.name }}</p>
      </div>
      <div class="chat-content" :style="{ height: '75%', width: '90%' ,border: '2px solid #ccc' }">
        <div class="message-container" v-for="(message, index) in messages" :key="index"
          :class="getMessageClass(message.isSent)"
        >
          <div v-if="message.isSent" class="message-container">
            <div class="bubble">
              <div class="message" v-html="message.content"></div>
            </div>
            <div class="avatar">
              <img src="../assets/my.jpg" alt="Avatar" class="avatar-image"/>
            </div>
          </div>
          <div v-if="!message.isSent" class="message-container">
            <div class="avatar">
              <img src="../assets/eclone_zhy.jpg" alt="Avatar" class="avatar-image"/>
            </div>
            <div class="bubble">
              <div class="message" v-html="message.content"
                @click.prevent="handleMessageClick($event)"
              >
              </div>
            </div>
          </div>
        </div>
      </div>
      <el-row :style="{ width: '100%' }">
        <AutomaticPrompt @keydown.enter="handleButtonClick" @updateState="getState"
                            ref="automaticPromptRef"></AutomaticPrompt>
        <el-button type="primary" plain style="width: 50px;" @click="handleButtonClick">发送</el-button>
      </el-row>
    </el-main>
  </el-container>
</el-container>
</div>
</template>



<script lang="ts" setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { UploadProps, UploadUserFile } from 'element-plus'
import { Upload, Minus, Plus } from '@element-plus/icons-vue'
import AutomaticPrompt from './AutomaticPrompt.vue';
import axios from 'axios';
import ImageViewer from "@luohc92/vue3-image-viewer";
import '@luohc92/vue3-image-viewer/dist/style.css';
import { useRouter } from 'vue-router';
import { computed } from 'vue';
import { useStore } from 'vuex';

const open1 = () => {
  ElMessage('This is a message.')
}
const open2 = (message_success) => {
  ElMessage({
    message: message_success,
    type: 'success',
  })
}
const open4 = (err_message) => {
  ElMessage.error(err_message)
}
const store = useStore();
const headers = computed(() => ({
  Authorization: `Token ${store.state.userToken}`
}));
const fileList = ref<UploadUserFile[]>([
  {
    name: 'element-plus-logo.svg',
    url: 'https://element-plus.org/images/element-plus-logo.svg',
  },
  {
    name: 'element-plus-logo2.svg',
    url: 'https://element-plus.org/images/element-plus-logo.svg',
  },
])

const handleRemove: UploadProps['onRemove'] = (file, uploadFiles) => {
  console.log(file, uploadFiles)
}

const handlePreview: UploadProps['onPreview'] = (uploadFile) => {
  console.log(uploadFile)
}

const handleExceed: UploadProps['onExceed'] = (files, uploadFiles) => {
  ElMessage.warning(
    `The limit is 3, you selected ${files.length} files this time, add up to ${
      files.length + uploadFiles.length
    } totally`
  )
}

const beforeRemove: UploadProps['beforeRemove'] = (uploadFile, uploadFiles) => {
  return ElMessageBox.confirm(
    `Cancel the transfer of ${uploadFile.name} ?`
  ).then(
    () => true,
    () => false
  )
}
const analysisResult = ref(''); // 默认为空字符串
const showEmpty = ref(true);
const handleUploadSuccess = (response) => {
  const message = response.message;
  console.log('文件上传成功', response);
  open2(message);
  if (response.body) {
        analysisResult.value = response.body;
        showEmpty.value = false;
      }
};

const handleUploadError = (err) => {
  console.error('文件上传失败', err);
  open4('文件上传失败');
};

// const beforeUpload = (file) => {
//   const accessToken = localStorage.getItem('accessToken');
//   file.headers = {
//     'Authorization': `Bearer ${accessToken}`,
//   };
// };
// const beforeUpload=(file)=> {
//     const token = this.$store.state.userToken;
//     // 动态设置上传时的请求头部
//     const headers = {
//       'Authorization': `Bearer ${token}`
//     };
//     // 你可能需要做一些其他的事情来处理文件或验证
//     return true; // 返回 true 继续上传
//   }
// do not use same name with ref
const form = reactive({
  name: 'eclone_chatbot',
  region: 'Default_choose',
})

const onSubmit = () => {
  open2('请求提交成功，请等待处理');
  axios.post('https://u406598-a03f-bbd2df92.westc.gpuhub.com:8443/api/process/', form)
    .then(response => {
      // 在这里处理后端返回的数据
      console.log('训练完成', response.data);
      open2('训练完成');
      // 可以根据后端返回的数据执行相应的操作
    })
    .catch(error => {
      // 处理发送请求过程中的错误
      console.error('发送请求出错:', error);
      open4("训练出错，请重新提交请求");
    });
}



const automaticPromptRef = ref('');
 
let msg: string = '';
const messages = ref([]);
//获取子组件中state的值，这个好像是写多余了，可以直接使用automaticPromptRef.value.setState('');获取state值
const getState = (v) => {
  msg = v;
};
 
//对机器人回复的【link】标签进行渲染（替换字符串）
const formatString = (str) => {
  str = str.replace(/(\[link submit="faqvote.*?\])/g, '<a class="underline-link" href="">');
  const replacedStr1 = str.replace(/(\[link.*?\])/g, '<br><a class="underline-link" href="">');
  const replacedStr2 = replacedStr1.replace(/\[\/link\]/g, `</a>`)
  const replacedStr3 = replacedStr2.replace(/\\r\\n/g, `<br>`)
  const replacedStr4 = replacedStr3.replace(/\\\\r\\\\n/g, ``)
  return replacedStr4;
}

//发送按钮
const handleButtonClick = () => {
  messages.value.push({content: msg, isSent: true});
  sendMsg(msg);
  automaticPromptRef.value.setState('');
};
//向后端发送请求逻辑
const sendMsg = async (msg: string) => {
  let responseMsg = '';
  try {
    //请求后端问题答案，并对问题答案进行封装，这里需要各位对各自的后端返回格式进行解析
    const response = await axios.post('https://u406598-a03f-bbd2df92.westc.gpuhub.com:8443/api/question/', { message: msg });
    //正常情况的文本处理
    if (response.data.content !== undefined) {
      responseMsg = formatString(response.data.content);
      console.log(responseMsg)
    }
    //图片处理
    // let mark = false;
    // let imageTxt = '';
    // let imageUrl = '';
    // for (let i = 0; i < response.data.commands.length; i++) {
    //   if (response.data.commands[i].name === 'imgmsg' || response.data.commands[i].name === 'txtimage') {
    //     mark = true;
    //     for (let j = 0; j < response.data.commands[i].args.length; j++) {
    //       if (response.data.commands[i].args[j].includes('http://')) {
    //         imageUrl += response.data.commands[i].args[j];
    //       } else {
    //         imageTxt += response.data.commands[i].args[j] + '<br>'
    //       }
    //     }
    //   }
    // }
    // if (mark) {
    //   responseMsg = responseMsg + '<br>' + imageTxt + '<img src="' + imageUrl + '" alt="Image" style="width: 200px; height: auto;">'
    // }
    if (response.data.relatedQuestions !== undefined && response.data.relatedQuestions.length !== 0) {
      responseMsg = responseMsg + '<br>您可能想问:'
      for (let i = 0; i < response.data.relatedQuestions.length; i++) {
        let responseIndex = i + 1
        responseMsg = responseMsg + '<br>' + responseIndex + ':' + '<a class="underline-link" href="">' + response.data.relatedQuestions[i] + '</a>'
      }
    }
  } catch (error) {
    console.error(error);
    responseMsg = '网络异常';
  }
  messages.value.push({content: responseMsg, isSent: false});
}
 
const handleMessageClick = (event) => {
  const target = event.target;
  if (target.tagName === 'A') {
    // 点击的是超链接
    // 执行相应的操作
    if (target.innerHTML === '解决') {
      alert('感谢您的使用')
    } else if (target.innerHTML === '未解决') {
      alert('很抱歉未能解决你的问题')
    } else {
      handleLinkClick(target.innerHTML);
    }
  } else if (target.tagName === 'IMG') {
    // 点击的图片进行放大操作
    ImageViewer({
        //切记额images这个参数是数组，我的target.valueof().src值是一个http的图片地址
      images: [target.valueOf().src],
      curIndex: 0,
      zIndex: 2000,
      showDownload: true,
      showThumbnail: true,
      handlePosition: "bottom",
      maskBgColor: "rgba(0,0,0,0.7)",
      onClose: () => {
        console.log("close");
      },
    });
 
  } else {
 
  }
}
 
const handleLinkClick = (msg) => {
  messages.value.push({content: msg, isSent: true})
  sendMsg(msg);
}
//消息框样式动态选择
const getMessageClass = (isSent) => {
  return isSent ? 'message-container-right' : 'message-container-left';
};
//进入页面直接发送请求从后端获取热点数据
onMounted(async () => {
  let responseMsg = '';
  try {
    const response = await axios.get(`https://u406598-a03f-bbd2df92.westc.gpuhub.com:8443/getHotAsk`);
    responseMsg = responseMsg + '<br>您可能想问:'
    for (let i = 0; i < response.data.length; i++) {
      let responseIndex = i + 1
      responseMsg = responseMsg + '<br>' + responseIndex + ':' + '<a class="underline-link" href="">' + response.data[i] + '</a>'
    }
  } catch (error) {
    console.error(error);
    responseMsg = '哈喽,我是数字人zhy';
  }
  messages.value.push({content: responseMsg, isSent: false})
})

//导航 
const activeIndex = ref('1')
const router = useRouter();

// ...

const handleSelect = (key, keyPath) => {
console.log(key, keyPath);

// 导航到 "FileUpload" 页面
if (key === '1') {
  router.push('/file-upload'); // 使用路由名称进行导航
}

// 导航到 "index" 页面
if (key === '2') {
  router.push('/manage'); // 使用路由名称进行导航
}
}

const value = ref('')

const options = [
  {
    value: 'Option1',
    label: 'checkpoint123',
  },
  {
    value: 'Option2',
    label: 'checkpoint124',
  },
  {
    value: 'Option3',
    label: 'checkpoint125',
  },
  {
    value: 'Option4',
    label: 'checkpoint126',
  },
  {
    value: 'Option5',
    label: 'checkpoint127',
  },
]
</script>





<style>
.underline-link {
  text-decoration: underline;
}
 
.message-container {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.chat-header {
  padding : 0px;
}

.el-main {
  padding : 0px;
}
 
.avatar {
  margin-left: 15px; /* 修改这里将头像放在消息框的右边 */
  margin-top: 10px;
}
 
.avatar-image {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
  margin-right: 15px;
}
 
.bubble {
  background-color: #e8e8e8;
  color: #000;
  padding: 10px;
  border-radius: 5px;
  margin-top: 10px;
}
 
.message {
  text-align: left;
  margin: 0;
}
 
.message-container-right {
  justify-content: flex-end;
}
 
.message-container-left {
  justify-content: flex-start;
}

html,
body,
#app,
.homeBox,
.el-container {
  padding: 0px;
  margin: 0px;
  height: 100%;
}

.centered-text {
  padding-top: 15px;
  text-align: center;
}

.flex-grow {
flex-grow: 1;
}

.chat-header {
  /* 样式保持不变，可根据需要调整 */
}

.chat-content {
  /* 样式保持不变，可根据需要调整 */
  overflow-y: auto; /* 如果内容超出，显示滚动条 */
}

.colortxt{
    font-size: 30px;
    background: linear-gradient(to right, red, blue);
    -webkit-background-clip: text;
    color: transparent;
}

.demo-progress .el-progress--line {
  margin-bottom: 15px;
  margin-right: 15px;
  max-width: 100px;
}
</style>

