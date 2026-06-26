<template>
  <el-card shadow="hover">
    <template #header>
      <span class="card-title">清洗日志</span>
    </template>

    <el-table
      :data="logs"
      border
      stripe
      v-loading="loading"
      empty-text="暂无清洗记录"
      style="width: 100%"
      max-height="400"
    >
      <el-table-column prop="batch_id" label="批次ID" min-width="180" />
      <el-table-column prop="file_name" label="文件名" min-width="160" show-overflow-tooltip />
      <el-table-column prop="raw_count" label="原始行数" min-width="90" align="right" />
      <el-table-column prop="cleaned_count" label="清洗后" min-width="80" align="right">
        <template #default="{ row }">
          <span :class="row.cleaned_count < row.raw_count ? 'text-warning' : ''">
            {{ row.cleaned_count }}
          </span>
        </template>
      </el-table-column>
      <el-table-column prop="duplicate_count" label="重复ID" min-width="80" align="right">
        <template #default="{ row }">
          <el-tag v-if="row.duplicate_count > 0" type="warning" size="small">
            {{ row.duplicate_count }}
          </el-tag>
          <span v-else>0</span>
        </template>
      </el-table-column>
      <el-table-column prop="invalid_numeric_count" label="异常数值" min-width="90" align="right">
        <template #default="{ row }">
          <el-tag v-if="row.invalid_numeric_count > 0" type="danger" size="small">
            {{ row.invalid_numeric_count }}
          </el-tag>
          <span v-else>0</span>
        </template>
      </el-table-column>
      <el-table-column prop="invalid_text_count" label="异常文本" min-width="90" align="right">
        <template #default="{ row }">
          <el-tag v-if="row.invalid_text_count > 0" type="info" size="small">
            {{ row.invalid_text_count }}
          </el-tag>
          <span v-else>0</span>
        </template>
      </el-table-column>
      <el-table-column prop="null_count" label="空值数" min-width="80" align="right" />
      <el-table-column prop="duration_ms" label="耗时(ms)" min-width="90" align="right">
        <template #default="{ row }">
          {{ formatDuration(row.duration_ms) }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" min-width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
            {{ row.status === 'success' ? '成功' : '失败' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="时间" min-width="150" />
    </el-table>
  </el-card>
</template>

<script setup>
defineProps({
  logs: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
});

function formatDuration(ms) {
  if (ms == null) return "-";
  return Number(ms).toLocaleString();
}
</script>

<style scoped>
.card-title {
  font-size: 16px;
  font-weight: 600;
}
.text-warning {
  color: #e6a23c;
  font-weight: 600;
}
</style>
