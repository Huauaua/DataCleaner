<template>
  <el-card shadow="hover">
    <template #header>
      <div class="card-header">
        <span class="card-title">清洗后数据预览</span>
        <span class="total-info">共 {{ total }} 条记录</span>
      </div>
    </template>

    <el-table
      :data="data"
      border
      stripe
      v-loading="loading"
      empty-text="暂无清洗数据"
      style="width: 100%"
      max-height="400"
    >
      <el-table-column prop="transaction_id" label="Transaction ID" min-width="200">
        <template #default="{ row }">
          <el-tag
            v-if="isRegenerated(row.transaction_id)"
            type="warning"
            size="small"
            effect="plain"
          >
            {{ row.transaction_id }}
          </el-tag>
          <span v-else>{{ row.transaction_id }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="item_name" label="商品名称" min-width="140" />
      <el-table-column prop="department" label="部门" min-width="110">
        <template #default="{ row }">
          <el-tag
            v-if="row.department === '未知部门'"
            type="info"
            size="small"
          >
            未知部门
          </el-tag>
          <span v-else>{{ row.department }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="sales_volume" label="销量" min-width="80" align="right">
        <template #default="{ row }">
          {{ formatInt(row.sales_volume) }}
        </template>
      </el-table-column>
      <el-table-column prop="retail_price" label="零售价" min-width="100" align="right">
        <template #default="{ row }">
          {{ formatPrice(row.retail_price) }}
        </template>
      </el-table-column>
      <el-table-column prop="purchase_price" label="进货价" min-width="100" align="right">
        <template #default="{ row }">
          {{ formatPrice(row.purchase_price) }}
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination-wrapper" v-if="total > perPage">
      <el-pagination
        v-model:current-page="currentPageModel"
        :page-size="perPage"
        :total="total"
        layout="prev, pager, next, total"
        background
      />
    </div>
  </el-card>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  data: { type: Array, default: () => [] },
  total: { type: Number, default: 0 },
  page: { type: Number, default: 1 },
  perPage: { type: Number, default: 20 },
  loading: { type: Boolean, default: false },
});

const emit = defineEmits(["page-change"]);

const currentPageModel = computed({
  get: () => props.page,
  set: (val) => emit("page-change", val),
});

function isRegenerated(id) {
  return id && id.toString().startsWith("TXN_");
}

function formatInt(val) {
  if (val == null) return "-";
  return Math.round(Number(val)).toLocaleString();
}

function formatPrice(val) {
  if (val == null) return "-";
  return Number(val).toFixed(2);
}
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
.total-info {
  font-size: 13px;
  color: #909399;
}
.pagination-wrapper {
  margin-top: 16px;
  display: flex;
  justify-content: center;
}
</style>
