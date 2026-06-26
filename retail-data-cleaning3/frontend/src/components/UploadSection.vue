<template>
  <el-card shadow="hover">
    <template #header>
      <div class="card-header">
        <span class="card-title">CSV 数据上传</span>
        <el-tag v-if="lastResult" type="success" size="small">
          上次批次: {{ lastResult.batch_id }}
        </el-tag>
      </div>
    </template>

    <el-upload
      class="upload-area"
      drag
      accept=".csv"
      :http-request="handleUpload"
      :show-file-list="false"
      :disabled="uploading"
    >
      <el-icon class="el-icon--upload"><upload-filled /></el-icon>
      <div class="el-upload__text">
        <template v-if="uploading">
          <el-icon class="is-loading"><loading /></el-icon>
          <span>正在清洗数据...</span>
        </template>
        <template v-else>
          将 CSV 文件拖到此处，或 <em>点击上传</em>
        </template>
      </div>
      <template #tip>
        <div class="el-upload__tip">
          支持 .csv 格式，需包含 transaction_id, item_name, department, sales_volume, retail_price, purchase_price 字段
        </div>
      </template>
    </el-upload>

    <!-- Upload result summary -->
    <div v-if="lastResult" class="result-summary">
      <el-row :gutter="16">
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value">{{ lastResult.raw_count }}</div>
            <div class="stat-label">原始行数</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value text-success">{{ lastResult.cleaned_count }}</div>
            <div class="stat-label">清洗后行数</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value text-warning">{{ lastResult.duplicate_count }}</div>
            <div class="stat-label">重复 ID</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value text-info">{{ lastResult.duration_ms }}ms</div>
            <div class="stat-label">清洗耗时</div>
          </div>
        </el-col>
      </el-row>
    </div>
  </el-card>
</template>

<script setup>
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { UploadFilled, Loading } from "@element-plus/icons-vue";
import api from "../api/request";

const emit = defineEmits(["uploaded"]);

const uploading = ref(false);
const lastResult = ref(null);

const handleUpload = async (options) => {
  uploading.value = true;
  lastResult.value = null;

  const formData = new FormData();
  formData.append("file", options.file);

  try {
    const res = await api.post("/upload", formData);
    lastResult.value = res.data;
    ElMessage.success(
      `清洗完成！原始 ${res.data.raw_count} 行 → 清洗后 ${res.data.cleaned_count} 行`
    );
    emit("uploaded", res.data);
  } catch (e) {
    const detail = e.response?.data?.detail || "上传失败，请检查文件格式";
    ElMessage.error(detail);
  } finally {
    uploading.value = false;
  }
};
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-title {
  font-size: 16px;
  font-weight: 600;
}
.upload-area {
  width: 100%;
}
.result-summary {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}
.stat-item {
  text-align: center;
  padding: 8px 0;
}
.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #303133;
}
.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
.text-success {
  color: #67c23a;
}
.text-warning {
  color: #e6a23c;
}
.text-info {
  color: #409eff;
}
</style>
