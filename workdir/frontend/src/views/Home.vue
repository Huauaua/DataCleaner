<template>
  <div class="home-container">
    <el-card shadow="hover" class="welcome-card">
      <template #header>
        <div class="card-header">
          <span>欢迎使用批量数据处理平台</span>
        </div>
      </template>
      <div class="welcome-content">
        <p>本平台提供强大的数据处理功能，支持多种文件格式，帮助您高效处理数据。</p>
        <div class="feature-grid">
          <el-card shadow="hover" class="feature-card">
            <div class="feature-icon">📁</div>
            <h3>文件上传</h3>
            <p>支持上传Excel、CSV、TXT等多种格式文件</p>
            <el-button type="primary" @click="$router.push('/upload')">开始上传</el-button>
          </el-card>
          
          <el-card shadow="hover" class="feature-card">
            <div class="feature-icon">🔧</div>
            <h3>数据处理</h3>
            <p>提供数据清洗、去重、格式转换等多种处理功能</p>
            <el-button type="primary" @click="$router.push('/tasks')">查看任务</el-button>
          </el-card>
          

          
          <el-card shadow="hover" class="feature-card">
            <div class="feature-icon">🔍</div>
            <h3>数据对比</h3>
            <p>对比两份数据，自动识别差异并可视化展示</p>
            <el-button type="primary" @click="$router.push('/compare')">开始对比</el-button>
          </el-card>
        </div>
      </div>
    </el-card>
    
    <el-card shadow="hover" class="stats-card">
      <template #header>
        <div class="card-header">
          <span>平台统计</span>
        </div>
      </template>
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-number">{{ totalTasks }}</div>
          <div class="stat-label">总任务数</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ completedTasks }}</div>
          <div class="stat-label">已完成任务</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ pendingTasks }}</div>
          <div class="stat-label">待处理任务</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ failedTasks }}</div>
          <div class="stat-label">失败任务</div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Home',
  data() {
    return {
      totalTasks: 0,
      completedTasks: 0,
      pendingTasks: 0,
      failedTasks: 0,
      totalComparisons: 0
    }
  },
  mounted() {
    this.fetchStats()
  },
  methods: {
    fetchStats() {
      axios.get('/stats/')
        .then(response => {
          this.totalTasks = response.data.total_tasks
          this.completedTasks = response.data.completed_tasks
          this.pendingTasks = response.data.pending_tasks + response.data.processing_tasks
          this.failedTasks = response.data.failed_tasks
          this.totalComparisons = response.data.total_comparisons
        })
        .catch(error => {
          console.error('获取统计数据失败:', error)
        })
    }
  }
}
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
}

.welcome-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.welcome-content {
  text-align: center;
  padding: 20px 0;
}

.welcome-content p {
  font-size: 16px;
  color: #606266;
  margin-bottom: 30px;
  line-height: 1.6;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-top: 30px;
}

.feature-card {
  text-align: center;
  transition: transform 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.feature-icon {
  font-size: 48px;
  margin-bottom: 15px;
}

.feature-card h3 {
  font-size: 18px;
  margin-bottom: 10px;
  color: #303133;
}

.feature-card p {
  font-size: 14px;
  color: #606266;
  margin-bottom: 20px;
  line-height: 1.5;
}

.stats-card {
  margin-top: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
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
</style>