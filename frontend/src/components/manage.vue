<template>
  <el-container>
    <el-header class="custom-header" style="height: 70px; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #ebebeb;">
      <div style="display: flex; align-items: center;">
        <img style="width: 100px; height: 70px; margin-right: 20px;" src="../assets/yt_logo.png" alt="忆 ta"/>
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
      <el-aside width="200px">
      <el-timeline style="max-width: 600px; margin-top:30px">
        <el-timeline-item
          v-for="(activity, index) in activities"
          :key="index"
          :icon="activity.icon"
          :type="activity.type"
          :color="activity.color"
          :size="activity.size"
          :hollow="activity.hollow"
          :timestamp="activity.timestamp"
        >
          {{ activity.content }}
        </el-timeline-item>
      </el-timeline>
      </el-aside>
      <el-main>
      <el-table :data="tableData" style="width: 100%" max-height="600">
        <el-table-column fixed prop="yt_time" label="Time" width="150" />
        <el-table-column prop="yt_username" label="Username" width="120" />
        <el-table-column prop="yt_opration" label="Operation" width="120" />
        <el-table-column prop="yt_state" label="State" width="120" />
        <el-table-column prop="yt_filename" label="Filename" width="600" />
        <el-table-column prop="yt_filesize" label="Filesize" width="120" />
        <el-table-column fixed="right" label="Operations" width="120">
          <template #default="scope">
            <el-button
              link
              type="primary"
              size="small"
              @click.prevent="deleteRow(scope.$index)"
            >
              Remove
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-button class="mt-4" style="width: 100%" @click="onAddItem">Add Item</el-button>
      </el-main>
    </el-container>
  </el-container>
</template>
  
<script lang="ts" setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router';
import dayjs from 'dayjs'
import { MoreFilled } from '@element-plus/icons-vue'


const router = useRouter();
const activeIndex = ref('2')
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


const now = new Date()

const tableData = ref([
  {
    yt_time: '2024-04-18 11:30:30',
    yt_username: '张恒钰',
    yt_opration: '上传文件',
    yt_state: '成功',
    yt_filename: 'wxchatdata_data.db',
    yt_filesize: '578.3MB',
  },
  {
    yt_time: '2024-04-18 11:30:49',
    yt_username: '张恒钰',
    yt_opration: '筛选训练txt',
    yt_state: '成功',
    yt_filename: '王老师chatdata.txt',
    yt_filesize: '0.2MB',
  },
  {
    yt_time: '2024-04-18 11:30:58',
    yt_username: '张恒钰',
    yt_opration: '开始训练',
    yt_state: '成功',
    yt_filename: 'random_checkpoint_asdfs3ag6sdfg.pth',
    yt_filesize: '0MB',
  },
  {
    yt_time: '2024-04-18 11:36:21',
    yt_username: '张恒钰',
    yt_opration: '结束训练',
    yt_state: '成功',
    yt_filename: 'random_checkpoint_asdfs3ag6sdfg.pth',
    yt_filesize: '29.4MB',
  },
  {
    yt_time: '2024-04-18 11:42:49',
    yt_username: '张恒钰',
    yt_opration: '筛选训练txt',
    yt_state: '成功',
    yt_filename: 'a公主chatdata.txt',
    yt_filesize: '0.7MB',
  },
  {
    yt_time: '2024-04-18 11:42:56',
    yt_username: '张恒钰',
    yt_opration: '开始训练',
    yt_state: '成功',
    yt_filename: 'random_checkpoint_gehroge12bjb.pth',
    yt_filesize: '0KB',
  },
  {
    yt_time: '2024-04-18 11:48:01',
    yt_username: '张恒钰',
    yt_opration: '结束训练',
    yt_state: '成功',
    yt_filename: 'random_checkpoint_gehroge12bjb.pth',
    yt_filesize: '31.4MB',
  },
  {
    yt_time: '2024-04-18 11:52:49',
    yt_username: '张恒钰',
    yt_opration: '筛选训练txt',
    yt_state: '成功',
    yt_filename: '默认chatdata.txt',
    yt_filesize: '1.57MB',
  },
  {
    yt_time: '2024-04-18 11:52:55',
    yt_username: '张恒钰',
    yt_opration: '开始训练',
    yt_state: '成功',
    yt_filename: 'random_checkpoint_fsrgre12sgae.pth',
    yt_filesize: '0MB',
  },
  {
    yt_time: '2024-04-18 11:59:01',
    yt_username: '张恒钰',
    yt_opration: '结束训练',
    yt_state: '成功',
    yt_filename: 'random_checkpoint_fsrgre12sgae.pth',
    yt_filesize: '35.8MB',
  },
])

const deleteRow = (index: number) => {
  tableData.value.splice(index, 1)
}

const onAddItem = () => {
  now.setDate(now.getDate() + 1)
  tableData.value.push({
    date: dayjs(now).format('YYYY-MM-DD'),
    name: 'Tom',
    state: 'California',
    city: 'Los Angeles',
    address: 'No. 189, Grove St, Los Angeles',
    zip: 'CA 90036',
  })
}

const activities = [
  {
    content: '对话',
    timestamp: '2024-04-18 12:37:30',
    size: 'large',
    type: 'primary',
    icon: MoreFilled,
  },
  {
    content: '对话',
    timestamp: '2024-04-18 12:37:38',
    color: '#0bbd87',
  },
  {
    content: '对话',
    timestamp: '2024-04-18 12:37:48',
    size: 'large',
  },
  {
    content: '对话',
    timestamp: '2024-04-18 12:37:57',
    type: 'primary',
    hollow: true,
  },
  {
    content: '对话',
    timestamp: '2024-04-18 12:38:05',
  },
  {
    content: '对话',
    timestamp: '2024-04-18 12:38:30',
    size: 'large',
    type: 'primary',
    icon: MoreFilled,
  },
  {
    content: '对话',
    timestamp: '2024-04-18 12:38:42',
    size: 'large',
    type: 'primary',
    icon: MoreFilled,
  },
  {
    content: '对话',
    timestamp: '2024-04-18 12:38:46',
    size: 'large',
    type: 'primary',
    icon: MoreFilled,
  },
]
</script>



<style>
.flex-grow {
  flex-grow: 1;
}
</style>
