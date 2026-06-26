<template>
  <div class="process-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>数据处理</span>
          <el-button type="primary" size="small" @click="runProcess">
            <el-icon><VideoPlay /></el-icon> 执行处理
          </el-button>
        </div>
      </template>
      
      <div class="process-content">
        <!-- 左侧：处理步骤列表 -->
        <div class="process-sidebar">
          <el-card shadow="hover" class="step-list-card">
            <template #header>
              <div class="step-list-header">
                <span>处理步骤</span>
                <el-button type="primary" size="small" @click="addStep">
                  <el-icon><CirclePlus /></el-icon> 添加步骤
                </el-button>
              </div>
            </template>
            
            <div class="step-list">
              <div
                v-for="(step, index) in processSteps"
                :key="step.id"
                class="step-item"
                :class="{ 'step-item-active': activeStepIndex === index }"
                @click="activeStepIndex = index"
              >
                <div class="step-index">{{ index + 1 }}</div>
                <div class="step-info">
                  <div class="step-name">{{ step.stepName }}</div>
                  <div class="step-type">{{ step.stepType }}</div>
                </div>
                <div class="step-actions">
                  <el-button size="small" @click.stop="moveStepUp(index)":disabled="index === 0">
                    <el-icon><Top /></el-icon>
                  </el-button>
                  <el-button size="small" @click.stop="moveStepDown(index)" :disabled="index === processSteps.length - 1">
                    <el-icon><Bottom /></el-icon>
                  </el-button>
                  <el-button size="small" type="danger" @click.stop="deleteStep(index)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </div>
              </div>
              
              <div v-if="processSteps.length === 0" class="empty-step-list">
                <el-empty description="暂无处理步骤" />
                <el-button type="primary" @click="addStep">添加第一步</el-button>
              </div>
            </div>
          </el-card>
        </div>
        
        <!-- 右侧：步骤配置 -->
        <div class="process-main">
          <el-card shadow="hover" class="step-config-card">
            <template #header>
              <div class="step-config-header">
                <span>步骤配置</span>
              </div>
            </template>
            
            <div v-if="activeStep" class="step-config">
              <el-form :model="activeStep" label-width="120px">
                <el-form-item label="步骤名称">
                  <el-input v-model="activeStep.stepName" placeholder="请输入步骤名称" />
                </el-form-item>
                
                <el-form-item label="处理类型">
                  <el-select v-model="activeStep.stepType" placeholder="请选择处理类型" @change="handleStepTypeChange">
                    <el-option label="数据清洗" value="clean" />
                    <el-option label="数据去重" value="deduplicate" />
                    <el-option label="格式转换" value="convert" />
                    <el-option label="字段拆分" value="split" />
                    <el-option label="字段合并" value="merge" />
                    <el-option label="条件筛选" value="filter" />
                    <el-option label="值替换" value="replace" />
                    <el-option label="按列排序" value="sort" />
                    <el-option label="计算衍生字段" value="calculate" />
                  </el-select>
                </el-form-item>
                
                <!-- 根据处理类型显示不同的配置项 -->
                <div v-if="activeStep.stepType === 'clean'" class="step-specific-config">
                  <el-form-item label="清洗规则">
                    <el-checkbox-group v-model="activeStep.config.rules">
                      <el-checkbox label="去除空值" />
                      <el-checkbox label="去除空格" />
                      <el-checkbox label="标准化日期格式" />
                      <el-checkbox label="标准化数字格式" />
                    </el-checkbox-group>
                  </el-form-item>
                </div>
                
                <div v-else-if="activeStep.stepType === 'deduplicate'" class="step-specific-config">
                  <el-form-item label="去重方式">
                    <el-radio-group v-model="activeStep.config.method">
                      <el-radio label="完全重复行" />
                      <el-radio label="指定字段重复" />
                    </el-radio-group>
                  </el-form-item>
                  
                  <el-form-item label="指定字段" v-if="activeStep.config.method === '指定字段重复'">
                    <el-select v-model="activeStep.config.fields" multiple placeholder="请选择字段">
                      <el-option label="字段1" value="field1" />
                      <el-option label="字段2" value="field2" />
                      <el-option label="字段3" value="field3" />
                    </el-select>
                  </el-form-item>
                </div>
                
                <div v-else-if="activeStep.stepType === 'filter'" class="step-specific-config">
                  <el-form-item label="筛选条件">
                    <el-input v-model="activeStep.config.condition" placeholder="请输入筛选条件，如：字段1 > 100" />
                  </el-form-item>
                </div>
                
                <div v-else-if="activeStep.stepType === 'sort'" class="step-specific-config">
                  <el-form-item label="排序字段">
                    <el-select v-model="activeStep.config.field" placeholder="请选择排序字段">
                      <el-option label="字段1" value="field1" />
                      <el-option label="字段2" value="field2" />
                      <el-option label="字段3" value="field3" />
                    </el-select>
                  </el-form-item>
                  
                  <el-form-item label="排序方式">
                    <el-radio-group v-model="activeStep.config.order">
                      <el-radio label="升序" value="asc" />
                      <el-radio label="降序" value="desc" />
                    </el-radio-group>
                  </el-form-item>
                </div>
                
                <div v-else class="step-specific-config">
                  <el-form-item label="配置">
                    <el-input
                      v-model="activeStep.config.custom"
                      type="textarea"
                      placeholder="请输入自定义配置"
                      :rows="4"
                    />
                  </el-form-item>
                </div>
              </el-form>
            </div>
            
            <div v-else class="no-step-selected">
              <el-empty description="请选择或添加一个处理步骤" />
            </div>
          </el-card>
        </div>
      </div>
    </el-card>
    
    <!-- 处理结果 -->
    <el-card shadow="hover" class="result-card" v-if="processResult">
      <template #header>
        <div class="card-header">
          <span>处理结果</span>
        </div>
      </template>
      
      <div class="result-content">
        <el-alert
          title="处理完成！"
          type="success"
          :closable="false"
          show-icon
        >
          <template #default>
            <div>
              <p>数据处理已成功完成，生成了 {{ processResult.resultFiles.length }} 个结果文件。</p>
            </div>
          </template>
        </el-alert>
        
        <el-table :data="processResult.resultFiles" style="margin-top: 20px;">
          <el-table-column prop="filename" label="文件名" />
          <el-table-column prop="fileType" label="文件类型" />
          <el-table-column prop="file_path" label="文件路径" show-overflow-tooltip />
          <el-table-column label="操作">
            <template #default="scope">
              <el-button type="primary" size="small" @click="downloadResult(scope.row)">
                <el-icon><Download /></el-icon> 下载
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script>
import { VideoPlay, CirclePlus, Top, Bottom, Delete, Download } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'Process',
  components: {
    VideoPlay,
    CirclePlus,
    Top,
    Bottom,
    Delete,
    Download
  },
  props: {
    taskId: {
      type: [String, Number],
      required: true
    }
  },
  data() {
    return {
      processSteps: [],
      activeStepIndex: null,
      processResult: null,
      stepIdCounter: 0,
      taskInfo: null
    }
  },
  computed: {
    activeStep() {
      if (this.activeStepIndex !== null && this.processSteps[this.activeStepIndex]) {
        return this.processSteps[this.activeStepIndex]
      }
      return null
    }
  },
  mounted() {
    this.fetchTaskInfo()
  },
  methods: {
    fetchTaskInfo() {
      // 优先使用 prop，回退到路由参数
      const id = this.taskId || this.$route?.params?.taskId
      if (!id) {
        this.$message.warning('缺少任务ID，请从任务列表进入')
        return
      }
      axios.get(`/task/${id}`)
        .then(response => {
          this.taskInfo = response.data
          // 加载已有的处理步骤
          if (response.data.process_steps && response.data.process_steps.length > 0) {
            this.processSteps = response.data.process_steps.map((step, index) => ({
              id: this.stepIdCounter++,
              stepName: `步骤${index + 1}`,
              stepType: step.step_type,
              config: step.config || {}
            }))
            if (this.processSteps.length > 0) {
              this.activeStepIndex = 0
            }
          }
        })
        .catch(error => {
          this.$message.error(`获取任务信息失败: ${error.response?.data?.detail || '请确认任务是否存在'}`)
        })
    },
    addStep() {
      const newStep = {
        id: this.stepIdCounter++,
        stepName: `步骤${this.processSteps.length + 1}`,
        stepType: 'clean',
        config: {
          rules: []
        }
      }
      this.processSteps.push(newStep)
      this.activeStepIndex = this.processSteps.length - 1
    },
    deleteStep(index) {
      this.processSteps.splice(index, 1)
      if (this.activeStepIndex === index) {
        this.activeStepIndex = null
      } else if (this.activeStepIndex > index) {
        this.activeStepIndex--
      }
    },
    moveStepUp(index) {
      if (index > 0) {
        const temp = this.processSteps[index]
        this.processSteps[index] = this.processSteps[index - 1]
        this.processSteps[index - 1] = temp
        this.activeStepIndex--
      }
    },
    moveStepDown(index) {
      if (index < this.processSteps.length - 1) {
        const temp = this.processSteps[index]
        this.processSteps[index] = this.processSteps[index + 1]
        this.processSteps[index + 1] = temp
        this.activeStepIndex++
      }
    },
    handleStepTypeChange() {
      // 根据处理类型重置配置
      const step = this.processSteps[this.activeStepIndex]
      switch (step.stepType) {
        case 'clean':
          step.config = { rules: [] }
          break
        case 'deduplicate':
          step.config = { method: '完全重复行', fields: [] }
          break
        case 'filter':
          step.config = { condition: '' }
          break
        case 'sort':
          step.config = { field: '', order: 'asc' }
          break
        default:
          step.config = { custom: '' }
      }
    },
    runProcess() {
      if (this.processSteps.length === 0) {
        this.$message.warning('请先添加处理步骤')
        return
      }

      const id = this.taskId || this.$route?.params?.taskId
      if (!id) {
        this.$message.warning('缺少任务ID')
        return
      }

      // 转换处理步骤格式
      const steps = this.processSteps.map((step, index) => ({
        step_type: step.stepType,
        config: step.config
      }))

      // 调用API执行处理
      axios.post(`/process/${id}`, { steps: steps })
        .then(response => {
          this.processResult = response.data
          this.$message.success('数据处理成功')
        })
        .catch(error => {
          this.$message.error(`处理失败: ${error.response?.data?.detail || '未知错误'}`)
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
.process-container {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.process-content {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 20px;
  margin-top: 20px;
}

.step-list-card {
  height: fit-content;
}

.step-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.step-list {
  max-height: 500px;
  overflow-y: auto;
}

.step-item {
  display: flex;
  align-items: center;
  padding: 12px;
  margin-bottom: 8px;
  background-color: #f5f7fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.step-item:hover {
  background-color: #ecf5ff;
}

.step-item-active {
  background-color: #ecf5ff;
  border-left: 4px solid #409eff;
}

.step-index {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background-color: #409eff;
  color: white;
  display: flex;
  justify-content: center;
  align-items: center;
  font-weight: bold;
  margin-right: 12px;
}

.step-info {
  flex: 1;
}

.step-name {
  font-weight: bold;
  margin-bottom: 4px;
}

.step-type {
  font-size: 12px;
  color: #606266;
}

.step-actions {
  display: flex;
  gap: 8px;
}

.empty-step-list {
  text-align: center;
  padding: 40px 0;
}

.no-step-selected {
  text-align: center;
  padding: 60px 0;
}

.result-card {
  margin-top: 20px;
}

.step-specific-config {
  background-color: #f9f9f9;
  padding: 15px;
  border-radius: 8px;
  margin-top: 15px;
}
</style>