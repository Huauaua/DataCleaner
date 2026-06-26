<template>
  <div class="compare-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>数据对比</span>
        </div>
      </template>
      
      <div class="compare-content">
        <!-- 文件上传区 -->
        <div class="file-upload-section">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-card shadow="hover" class="file-card">
                <template #header>
                  <div class="file-card-header">
                    <span>文件1</span>
                  </div>
                </template>
                
                <el-upload
                  class="upload-demo"
                  drag
                  action=""
                  :auto-upload="false"
                  :on-change="handleFile1Change"
                  :file-list="file1List"
                  :limit="1"
                  accept=".xlsx,.xls,.csv,.txt"
                  :on-exceed="handleExceed"
                >
                  <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
                  <div class="el-upload__text">
                    将文件拖到此处，或 <em>点击上传</em>
                  </div>
                </el-upload>
              </el-card>
            </el-col>
            
            <el-col :span="12">
              <el-card shadow="hover" class="file-card">
                <template #header>
                  <div class="file-card-header">
                    <span>文件2</span>
                  </div>
                </template>
                
                <el-upload
                  class="upload-demo"
                  drag
                  action=""
                  :auto-upload="false"
                  :on-change="handleFile2Change"
                  :file-list="file2List"
                  :limit="1"
                  accept=".xlsx,.xls,.csv,.txt"
                  :on-exceed="handleExceed"
                >
                  <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
                  <div class="el-upload__text">
                    将文件拖到此处，或 <em>点击上传</em>
                  </div>
                </el-upload>
              </el-card>
            </el-col>
          </el-row>
          
          <div class="compare-actions">
            <el-button type="primary" @click="runCompare" :disabled="!file1List.length || !file2List.length">
              <el-icon><CirclePlus /></el-icon> 开始对比
            </el-button>
            <el-button @click="clearFiles">
              <el-icon><Delete /></el-icon> 清空列表
            </el-button>
          </div>
        </div>
        
        <!-- 对比结果区 -->
        <div v-if="compareResult" class="compare-result-section">
          <el-card shadow="hover" class="result-card">
            <template #header>
              <div class="result-card-header">
                <span>对比结果</span>
              </div>
            </template>
            
            <div class="result-content">
              <el-alert
                title="对比完成！"
                type="success"
                :closable="false"
                show-icon
              >
                <template #default>
                  <div>
                    <p>已完成两份数据的对比，共发现 {{ compareResult.differences.length }} 处差异。</p>
                  </div>
                </template>
              </el-alert>
              
              <!-- 差异概览 -->
              <el-card shadow="hover" class="overview-card">
                <template #header>
                  <div class="overview-header">
                    <span>差异概览</span>
                  </div>
                </template>
                
                <div class="overview-stats">
                  <div class="stat-item">
                    <div class="stat-number">{{ compareResult.differences.length }}</div>
                    <div class="stat-label">总差异数</div>
                  </div>
                  <div class="stat-item">
                    <div class="stat-number">{{ fieldDiffCount }}</div>
                    <div class="stat-label">字段差异</div>
                  </div>
                  <div class="stat-item">
                    <div class="stat-number">{{ valueDiffCount }}</div>
                    <div class="stat-label">值差异</div>
                  </div>
                  <div class="stat-item">
                    <div class="stat-number">{{ rowDiffCount }}</div>
                    <div class="stat-label">行差异</div>
                  </div>
                </div>
              </el-card>
              
              <!-- 差异详情 -->
              <el-card shadow="hover" class="details-card">
                <template #header>
                  <div class="details-header">
                    <span>差异详情</span>
                  </div>
                </template>
                
                <el-table
                  :data="compareResult.differences"
                  style="width: 100%"
                  border
                >
                  <el-table-column prop="field" label="字段名称" />
                  <el-table-column prop="file1_value" label="文件1值" show-overflow-tooltip />
                  <el-table-column prop="file2_value" label="文件2值" show-overflow-tooltip />
                  <el-table-column prop="diff_type" label="差异类型">
                    <template #default="scope">
                      <el-tag
                        :type="scope.row.diff_type === 'field_diff' ? 'warning' : 
                               scope.row.diff_type === 'value_diff' ? 'danger' : 'info'"
                      >
                        {{ scope.row.diff_type === 'field_diff' ? '字段差异' : 
                           scope.row.diff_type === 'value_diff' ? '值差异' : '行差异' }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="description" label="差异描述" show-overflow-tooltip />
                </el-table>
              </el-card>
              

            </div>
          </el-card>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { UploadFilled, CirclePlus, Delete } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'Compare',
  components: {
    UploadFilled,
    CirclePlus,
    Delete
  },
  data() {
    return {
      file1List: [],
      file2List: [],
      compareResult: null
    }
  },

  computed: {
    // 计算各种类型的差异数量
    fieldDiffCount() {
      return this.compareResult?.differences?.filter(diff => diff.diff_type === 'field_diff').length || 0
    },
    valueDiffCount() {
      return this.compareResult?.differences?.filter(diff => diff.diff_type === 'value_diff').length || 0
    },
    rowDiffCount() {
      return this.compareResult?.differences?.filter(diff => diff.diff_type === 'row_diff').length || 0
    }
  },
  methods: {
    handleFile1Change(file, fileList) {
      this.file1List = fileList
    },
    handleFile2Change(file, fileList) {
      this.file2List = fileList
    },
    handleExceed(files, fileList) {
      this.$message.warning(`当前限制只能上传 1 个文件，本次选择了 ${files.length} 个文件，已自动过滤多余文件。`)
    },
    clearFiles() {
      this.file1List = []
      this.file2List = []
      this.compareResult = null
    },
    runCompare() {
      if (!this.file1List.length || !this.file2List.length) {
        this.$message.warning('请先选择两个文件')
        return
      }

      const formData = new FormData()
      formData.append('file1', this.file1List[0].raw)
      formData.append('file2', this.file2List[0].raw)

      // 调用API执行对比（不设置 Content-Type，让浏览器自动处理 multipart boundary）
      axios.post('/compare/', formData)
        .then(response => {
          // 正确设置对比结果
          this.compareResult = response.data.result || response.data
          this.$message.success('数据对比成功')
        })
        .catch(error => {
          this.$message.error(`对比失败: ${error.response?.data?.detail || '未知错误'}`)
        })
    },

  }
}
</script>

<style scoped>
.compare-container {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.compare-content {
  margin-top: 20px;
}

.file-upload-section {
  margin-bottom: 20px;
}

.file-card {
  margin-bottom: 20px;
}

.file-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.compare-actions {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.compare-result-section {
  margin-top: 20px;
}

.result-card {
  margin-top: 20px;
}

.result-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-content {
  margin-top: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.overview-card {
  margin-bottom: 20px;
}

.overview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.overview-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-top: 10px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.stat-number {
  font-size: 36px;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 14px;
  color: #606266;
}

.details-card {
  margin-bottom: 20px;
}

.details-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-card {
  margin-top: 20px;
}

.chart-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.compare-chart-container {
  width: 100%;
  height: 400px;
  margin-top: 20px;
}
</style>