<template>
  <div class="tasks-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>任务管理</span>
          <el-button type="primary" @click="$router.push('/upload')">
            <el-icon><CirclePlus /></el-icon> 新建任务
          </el-button>
        </div>
      </template>
      
      <div class="tasks-content">
        <!-- 任务筛选和搜索 -->
        <div class="tasks-filter">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索任务名称或描述"
            :prefix-icon="Search"
            clearable
            @input="handleSearch"
          >
          </el-input>
          
          <el-select v-model="statusFilter" placeholder="筛选状态" clearable @change="handleFilter">
            <el-option label="全部" value="" />
            <el-option label="待处理" value="pending" />
            <el-option label="处理中" value="processing" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
          </el-select>
          
          <el-button type="primary" @click="refreshTasks">
            <el-icon><Refresh /></el-icon> 刷新列表
          </el-button>
        </div>
        
        <!-- 任务列表 -->
        <div class="tasks-list">
          <el-table
            v-loading="loading"
            :data="tasksData"
            style="width: 100%"
            border
            @sort-change="handleSort"
          >
            <el-table-column prop="id" label="任务ID" sortable width="80" />
            <el-table-column prop="name" label="任务名称" sortable show-overflow-tooltip />
            <el-table-column prop="description" label="任务描述" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag
                  :type="scope.row.status === 'completed' ? 'success' : 
                         scope.row.status === 'processing' ? 'warning' : 
                         scope.row.status === 'failed' ? 'danger' : 'info'"
                >
                  {{ scope.row.status === 'pending' ? '待处理' : 
                     scope.row.status === 'processing' ? '处理中' : 
                     scope.row.status === 'completed' ? '已完成' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" sortable width="180" />
            <el-table-column prop="updated_at" label="更新时间" sortable width="180" />
            <el-table-column label="操作" width="200">
              <template #default="scope">
                <el-button
                  type="primary"
                  size="small"
                  @click="goToProcess(scope.row.id)"
                  :disabled="scope.row.status === 'processing'"
                >
                  <el-icon><Edit /></el-icon> 处理
                </el-button>

                <el-button
                  type="danger"
                  size="small"
                  @click="deleteTask(scope.row.id)"
                >
                  <el-icon><Delete /></el-icon> 删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <!-- 分页 -->
        <div class="tasks-pagination">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            :total="totalTasks"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          >
          </el-pagination>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { CirclePlus, Search, Refresh, Edit, Delete } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'Tasks',
  components: {
    CirclePlus,
    Search,
    Refresh,
    Edit,
    Delete
  },
  data() {
    return {
      tasksData: [],
      totalTasks: 0,
      currentPage: 1,
      pageSize: 10,
      loading: false,
      searchKeyword: '',
      statusFilter: '',
      sortBy: '',
      sortOrder: ''
    }
  },
  mounted() {
    this.fetchTasks()
  },
  methods: {
    fetchTasks() {
      this.loading = true

      // 调用API获取任务列表
      const params = {
        skip: (this.currentPage - 1) * this.pageSize,
        limit: this.pageSize
      }

      // 添加搜索参数
      if (this.searchKeyword) {
        params.search = this.searchKeyword
      }

      // 添加状态筛选参数
      if (this.statusFilter) {
        params.status = this.statusFilter
      }

      // 添加排序参数
      if (this.sortBy) {
        params.sort_by = this.sortBy
        params.sort_order = this.sortOrder === 'ascending' ? 'asc' : 'desc'
      }

      axios.get('/tasks/', { params })
        .then(response => {
          this.tasksData = response.data.tasks.map(task => ({
            ...task,
            created_at: new Date(task.created_at).toLocaleString(),
            updated_at: new Date(task.updated_at).toLocaleString()
          }))
          this.totalTasks = response.data.total
          this.loading = false
        })
        .catch(error => {
          this.$message.error(`获取任务列表失败: ${error.response?.data?.detail || '未知错误'}`)
          this.loading = false
        })
    },
    refreshTasks() {
      this.currentPage = 1
      this.fetchTasks()
    },
    handleSearch() {
      // 搜索功能，实际应该调用API
      this.currentPage = 1
      this.fetchTasks()
    },
    handleFilter() {
      // 筛选功能，实际应该调用API
      this.currentPage = 1
      this.fetchTasks()
    },
    handleSort({ prop, order }) {
      this.sortBy = prop
      this.sortOrder = order
      this.fetchTasks()
    },
    handleSizeChange(newSize) {
      this.pageSize = newSize
      this.currentPage = 1
      this.fetchTasks()
    },
    handleCurrentChange(newPage) {
      this.currentPage = newPage
      this.fetchTasks()
    },
    goToProcess(taskId) {
      this.$router.push(`/process/${taskId}`)
    },

    deleteTask(taskId) {
      this.$confirm('确定要删除这个任务吗？删除后无法恢复。', '删除确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
        .then(() => {
          // 调用API删除任务
          axios.delete(`/task/${taskId}`)
            .then(() => {
              this.$message.success('任务删除成功')
              this.fetchTasks()
            })
            .catch(error => {
              this.$message.error(`删除失败: ${error.response?.data?.detail || '未知错误'}`)
            })
        })
        .catch(() => {
          // 取消删除
        })
    }
  }
}
</script>

<style scoped>
.tasks-container {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tasks-content {
  margin-top: 20px;
}

.tasks-filter {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  align-items: center;
}

.tasks-filter .el-input {
  width: 300px;
}

.tasks-list {
  margin-bottom: 20px;
}

.tasks-pagination {
  display: flex;
  justify-content: flex-end;
}
</style>