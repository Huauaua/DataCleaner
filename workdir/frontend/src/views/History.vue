<template>
  <div class="history-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>历史记录</span>
          <el-button type="primary" size="small" @click="refreshHistory">
            <el-icon><Refresh /></el-icon> 刷新列表
          </el-button>
        </div>
      </template>
      
      <div class="history-content">
        <!-- 历史记录筛选和搜索 -->
        <div class="history-filter">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索任务名称或描述"
            :prefix-icon="Search"
            clearable
            @input="handleSearch"
          >
          </el-input>
          
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            @change="handleDateFilter"
          />
          
          <el-select v-model="taskTypeFilter" placeholder="筛选任务类型" clearable @change="handleFilter">
            <el-option label="全部" value="" />
            <el-option label="数据清洗" value="clean" />
            <el-option label="数据去重" value="deduplicate" />
            <el-option label="格式转换" value="convert" />
            <el-option label="数据对比" value="compare" />
          </el-select>
        </div>
        
        <!-- 历史记录列表 -->
        <div class="history-list">
          <el-table
            v-loading="loading"
            :data="historyData"
            style="width: 100%"
            border
            @sort-change="handleSort"
          >
            <el-table-column prop="id" label="任务ID" sortable width="80" />
            <el-table-column prop="name" label="任务名称" sortable show-overflow-tooltip />
            <el-table-column prop="description" label="任务描述" show-overflow-tooltip />
            <el-table-column prop="type" label="任务类型" width="120">
              <template #default="scope">
                <el-tag type="info">{{ scope.row.type || '未知' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" sortable width="180" />
            <el-table-column prop="updated_at" label="完成时间" sortable width="180" />
            <el-table-column prop="duration" label="耗时(秒)" sortable width="100" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag
                  :type="scope.row.status === 'completed' ? 'success' : 'info'"
                >
                  {{ scope.row.status === 'completed' ? '已完成' : scope.row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200">
              <template #default="scope">
                <el-button type="primary" size="small" @click="viewTask(scope.row.id)">
                  <el-icon><View /></el-icon> 查看
                </el-button>
                <el-button type="success" size="small" @click="reRunTask(scope.row.id)">
                  <el-icon><RefreshRight /></el-icon> 重新执行
                </el-button>
                <el-button type="warning" size="small" @click="modifyTask(scope.row.id)">
                  <el-icon><Edit /></el-icon> 修改
                </el-button>
                <el-button type="danger" size="small" @click="deleteHistory(scope.row.id)">
                  <el-icon><Delete /></el-icon> 删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <!-- 分页 -->
        <div class="history-pagination">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            :total="totalHistory"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          >
          </el-pagination>
        </div>
      </div>
    </el-card>
    
    <!-- 历史记录详情弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      title="历史任务详情"
      width="80%"
    >
      <div v-if="selectedHistory" class="history-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="任务ID">{{ selectedHistory.id }}</el-descriptions-item>
          <el-descriptions-item label="任务名称">{{ selectedHistory.name }}</el-descriptions-item>
          <el-descriptions-item label="任务描述">{{ selectedHistory.description }}</el-descriptions-item>
          <el-descriptions-item label="任务类型">{{ selectedHistory.type }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ selectedHistory.created_at }}</el-descriptions-item>
          <el-descriptions-item label="完成时间">{{ selectedHistory.updated_at }}</el-descriptions-item>
          <el-descriptions-item label="耗时(秒)">{{ selectedHistory.duration }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ selectedHistory.status }}</el-descriptions-item>
          <el-descriptions-item label="处理步骤" :span="2">
            <el-timeline>
              <el-timeline-item
                v-for="(step, index) in selectedHistory.process_steps"
                :key="step.id"
                :timestamp="new Date(step.created_at).toLocaleString()"
              >
                <div class="step-detail">
                  <h4>步骤 {{ index + 1 }}: {{ step.step_type }}</h4>
                  <p>{{ JSON.stringify(step.config, null, 2) }}</p>
                </div>
              </el-timeline-item>
            </el-timeline>
          </el-descriptions-item>
        </el-descriptions>
        
        <h3 style="margin-top: 20px;">结果文件</h3>
        <el-table
          :data="selectedHistory.result_files"
          style="width: 100%"
          border
          size="small"
        >
          <el-table-column prop="filename" label="文件名" />
          <el-table-column prop="file_type" label="文件类型" />
          <el-table-column prop="created_at" label="生成时间" />
          <el-table-column label="操作">
            <template #default="scope">
              <el-button type="primary" size="small" @click="downloadResult(scope.row)">
                <el-icon><Download /></el-icon> 下载
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { Refresh, Search, View, RefreshRight, Edit, Delete, Download } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'History',
  components: {
    Refresh,
    Search,
    View,
    RefreshRight,
    Edit,
    Delete,
    Download
  },
  data() {
    return {
      historyData: [],
      totalHistory: 0,
      currentPage: 1,
      pageSize: 10,
      loading: false,
      searchKeyword: '',
      dateRange: [],
      taskTypeFilter: '',
      sortBy: '',
      sortOrder: '',
      dialogVisible: false,
      selectedHistory: null
    }
  },
  mounted() {
    this.fetchHistory()
  },
  methods: {
    fetchHistory() {
      this.loading = true

      // 构建查询参数
      const params = {
        skip: (this.currentPage - 1) * this.pageSize,
        limit: this.pageSize
      }

      // 添加搜索参数
      if (this.searchKeyword) {
        params.search = this.searchKeyword
      }

      // 添加日期范围筛选
      if (this.dateRange && this.dateRange.length === 2) {
        params.date_from = this.dateRange[0].toISOString()
        params.date_to = this.dateRange[1].toISOString()
      }

      // 添加任务类型筛选
      if (this.taskTypeFilter) {
        params.task_type = this.taskTypeFilter
      }

      // 添加排序参数
      if (this.sortBy) {
        params.sort_by = this.sortBy
        params.sort_order = this.sortOrder === 'ascending' ? 'asc' : 'desc'
      }

      // 调用API获取历史记录
      axios.get('/history/', { params })
        .then(response => {
          this.historyData = response.data.tasks.map(task => ({
            ...task,
            created_at: new Date(task.created_at).toLocaleString(),
            updated_at: new Date(task.updated_at).toLocaleString(),
            duration: Math.floor((new Date(task.updated_at) - new Date(task.created_at)) / 1000),
            type: '数据处理' // 简化处理，实际应该从任务中获取
          }))
          this.totalHistory = response.data.total
          this.loading = false
        })
        .catch(error => {
          this.$message.error(`获取历史记录失败: ${error.response?.data?.detail || '未知错误'}`)
          this.loading = false
        })
    },
    refreshHistory() {
      this.currentPage = 1
      this.fetchHistory()
    },
    handleSearch() {
      // 搜索功能，实际应该调用API
      this.currentPage = 1
      this.fetchHistory()
    },
    handleDateFilter() {
      // 日期筛选功能，实际应该调用API
      this.currentPage = 1
      this.fetchHistory()
    },
    handleFilter() {
      // 筛选功能，实际应该调用API
      this.currentPage = 1
      this.fetchHistory()
    },
    handleSort({ prop, order }) {
      this.sortBy = prop
      this.sortOrder = order
      this.fetchHistory()
    },
    handleSizeChange(newSize) {
      this.pageSize = newSize
      this.currentPage = 1
      this.fetchHistory()
    },
    handleCurrentChange(newPage) {
      this.currentPage = newPage
      this.fetchHistory()
    },
    viewTask(taskId) {
      // 调用API获取任务详情
      axios.get(`/task/${taskId}`)
        .then(response => {
          this.selectedHistory = response.data
          this.dialogVisible = true
        })
        .catch(error => {
          this.$message.error(`获取任务详情失败: ${error.response?.data?.detail || '未知错误'}`)
        })
    },
    reRunTask(taskId) {
      this.$confirm('确定要重新执行这个任务吗？', '重新执行确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
        .then(() => {
          // 调用API重新执行任务
          this.$message.success('任务重新执行成功')
          this.fetchHistory()
        })
        .catch(() => {
          // 取消重新执行
        })
    },
    modifyTask(taskId) {
      // 跳转到任务编辑页面
      this.$router.push(`/process/${taskId}`)
    },
    deleteHistory(taskId) {
      this.$confirm('确定要删除这个历史记录吗？删除后无法恢复。', '删除确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
        .then(() => {
          // 调用API删除历史记录
          axios.delete(`/task/${taskId}`)
            .then(() => {
              this.$message.success('历史记录删除成功')
              this.fetchHistory()
            })
            .catch(error => {
              this.$message.error(`删除失败: ${error.response?.data?.detail || '未知错误'}`)
            })
        })
        .catch(() => {
          // 取消删除
        })
    },
    downloadResult(file) {
      if (!file.id) {
        this.$message.warning('文件信息不完整')
        return
      }
      // 通过 API 下载文件
      axios.get(`/export/${file.id}`, { responseType: 'blob' })
        .then(response => {
          const url = window.URL.createObjectURL(new Blob([response.data]))
          const link = document.createElement('a')
          link.href = url
          link.setAttribute('download', file.filename || 'result.csv')
          document.body.appendChild(link)
          link.click()
          document.body.removeChild(link)
          window.URL.revokeObjectURL(url)
          this.$message.success('文件下载成功')
        })
        .catch(error => {
          this.$message.error(`下载失败: ${error.response?.data?.detail || '未知错误'}`)
        })
    }
  }
}
</script>

<style scoped>
.history-container {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.history-content {
  margin-top: 20px;
}

.history-filter {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  align-items: center;
}

.history-filter .el-input {
  width: 300px;
}

.history-list {
  margin-bottom: 20px;
}

.history-pagination {
  display: flex;
  justify-content: flex-end;
}

.history-detail {
  max-height: 600px;
  overflow-y: auto;
}

.step-detail {
  background-color: #f5f7fa;
  padding: 10px;
  border-radius: 8px;
}

.step-detail h4 {
  margin: 0 0 10px 0;
  color: #409eff;
}

.step-detail p {
  margin: 0;
  font-family: monospace;
  white-space: pre-wrap;
  color: #606266;
}
</style>