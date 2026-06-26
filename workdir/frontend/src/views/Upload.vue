<template>
  <div class="upload-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>文件上传</span>
        </div>
      </template>
      <div class="upload-content">
        <el-upload
          class="upload-demo"
          drag
          action=""
          :auto-upload="false"
          :on-change="handleFileChange"
          :file-list="fileList"
          :limit="10"
          multiple
          accept=".xlsx,.xls,.csv,.txt"
          :on-exceed="handleExceed"
        >
          <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
          <div class="el-upload__text">
            将文件拖到此处，或 <em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              支持上传 Excel (.xlsx, .xls)、CSV (.csv)、TXT (.txt) 格式文件，单个文件大小不超过 100MB
            </div>
          </template>
        </el-upload>
        
        <div class="upload-actions">
          <el-button type="primary" @click="submitUpload" :disabled="!fileList.length">
            <el-icon><CirclePlus /></el-icon> 开始上传
          </el-button>
          <el-button @click="clearFiles">
            <el-icon><Delete /></el-icon> 清空列表
          </el-button>
        </div>
        
        <div v-if="uploadProgress > 0 && uploadProgress < 100" class="upload-progress">
          <el-progress :percentage="uploadProgress" :status="'success'" />
          <span>上传进度: {{ uploadProgress }}%</span>
        </div>
        
        <el-alert
          v-if="uploadSuccess"
          title="上传成功！"
          type="success"
          :closable="false"
          show-icon
        >
          <template #default>
            <div>
              <p>文件已成功上传，即将跳转到数据处理页面...</p>
              <el-button type="primary" size="small" @click="goToProcess">立即处理</el-button>
            </div>
          </template>
        </el-alert>
        
        <el-alert
          v-if="uploadError"
          title="上传失败"
          type="error"
          :closable="true"
          @close="uploadError = ''"
          show-icon
        >
          {{ uploadError }}
        </el-alert>
      </div>
    </el-card>
  </div>
</template>

<script>
import { UploadFilled, CirclePlus, Delete } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'Upload',
  components: {
    UploadFilled,
    CirclePlus,
    Delete
  },
  data() {
    return {
      fileList: [],
      uploadProgress: 0,
      uploadSuccess: false,
      uploadError: '',
      taskId: null
    }
  },
  methods: {
    handleFileChange(file, fileList) {
      this.fileList = fileList
      this.uploadError = ''
      this.uploadSuccess = false
      this.uploadProgress = 0
    },
    handleExceed(files, fileList) {
      this.$message.warning(`当前限制最多上传 10 个文件，本次选择了 ${files.length} 个文件，超出限制的部分已自动过滤。`)
    },
    submitUpload() {
      if (!this.fileList.length) {
        this.$message.warning('请先选择文件')
        return
      }

      const formData = new FormData()
      // 支持多文件上传
      this.fileList.forEach(file => {
        formData.append('files', file.raw)
      })

      this.uploadProgress = 10

      // 模拟上传进度
      const progressInterval = setInterval(() => {
        if (this.uploadProgress < 90) {
          this.uploadProgress += 10
        }
      }, 500)

      // 调用上传 API（不设置 Content-Type，让浏览器自动处理 multipart boundary）
      axios.post('/upload/', formData, {
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total) {
            this.uploadProgress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          }
        }
      })
      .then(response => {
        clearInterval(progressInterval)
        this.uploadProgress = 100
        this.uploadSuccess = true
        this.taskId = response.data.task_id

        // 3秒后自动跳转到处理页面
        setTimeout(() => {
          this.goToProcess()
        }, 3000)
      })
      .catch(error => {
        clearInterval(progressInterval)
        this.uploadError = error.response?.data?.detail || '文件上传失败，请重试'
        this.uploadProgress = 0
      })
    },
    clearFiles() {
      this.fileList = []
      this.uploadProgress = 0
      this.uploadSuccess = false
      this.uploadError = ''
      this.taskId = null
    },
    goToProcess() {
      if (this.taskId) {
        this.$router.push(`/process/${this.taskId}`)
      }
    }
  }
}
</script>

<style scoped>
.upload-container {
  max-width: 800px;
  margin: 0 auto;
}

.upload-content {
  padding: 20px;
}

.upload-demo {
  margin-bottom: 20px;
}

.upload-actions {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
}

.upload-progress {
  margin-bottom: 20px;
}

.upload-progress span {
  display: block;
  margin-top: 10px;
  text-align: center;
  color: #606266;
}

.el-alert {
  margin-top: 20px;
}
</style>